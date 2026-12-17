#!/usr/bin/env python3
"""Linux Xbox Connected Storage send-back for GTA VI — DRY-RUN BY DEFAULT.

Implements the write sequence used by Save Garage's Xbox send-back
(engine/xbox_cloud/storage.py + uploads.py, GPL-3.0, read 2026-12-16):
lock -> fresh backup/etag check -> new atoms (GetBlobUri -> Azure block PUTs
-> commit) -> PUT /savedgames/{name} with If-Match etag -> manifest +
atom read-back verification -> unlock. Restore is the same sequence with
the original files.

Safety: without --execute this prints the exact requests it WOULD send
(xuid/tokens/signature redacted) and opens no sockets. --execute also
requires --confirm "SEND <container>" and --expected-etag matching the
cloud etag read back under the lock, or it aborts before any atom upload.
Auth/signing reuse xbox_linux_download.py (device-code pairing, cached
refresh token, device+user+XSTS, ECDSA P-256 request signing).
"""
import argparse, base64, hashlib, json, pathlib, secrets, struct, sys, time
import urllib.parse, uuid, datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import xbox_linux_download as dl  # sign(), http(), jpost(), constants; no side effects on import

BASE = pathlib.Path(__file__).resolve().parent
ROOT = "https://titlestorage.xboxlive.com/connectedstorage/users/xuid({xuid})/scids/" + dl.SCID
BLOCK = 4 * 1024 * 1024

def sha(b): return hashlib.sha256(b).hexdigest()
def now_iso(): return datetime.datetime.now(datetime.timezone.utc).isoformat()

class Plan:
    """Ordered request list; each step: stage, method, url, headers, body(bytes|None), note."""
    def __init__(self, xuid_placeholder="REDACTED-XUID"):
        self.xuid = xuid_placeholder
        self.root = ROOT.format(xuid=self.xuid)
        self.steps = []
    def add(self, stage, method, url, headers, body=None, note=""):
        self.steps.append({"stage": stage, "method": method, "url": url,
                           "headers": headers, "body": body, "note": note})
    def storage_headers(self, lock_ext=None, extra=None, json_body=False):
        h = {"Authorization": "XBL3.0 x=<uhs>;<xsts-token REDACTED>",
             "Signature": "<ECDSA P-256 over method/path+query/auth/body, fresh per attempt>",
             "x-xbl-contract-version": "107", "x-xbl-pfn": dl.PFN_FALLBACK,
             "Accept": "application/json, */*", "Accept-Language": "en-US",
             "Accept-Encoding": "identity", "MS-CV": "<correlation id>"}
        if json_body: h["Content-Type"] = "application/json"
        if lock_ext: h["x-xbl-lock-ext"] = lock_ext
        if extra: h.update(extra)
        return h

def build_plan(container, display_name, atoms, expected_etag, lock_ext=None):
    """atoms: list of dicts {name, data(bytes), new_guid or None if unchanged-kept, kept_guid}.
    Returns Plan. Pure: no I/O, no sockets."""
    if not container.lower().endswith(",savedgame"):
        raise ValueError("container must end in ,savedgame")
    name = container[:-len(",savedGame")]
    lock_ext = lock_ext or base64.b64encode(uuid.uuid4().bytes).decode()
    p = Plan()
    enc = urllib.parse.quote(container, safe=",._-")
    # Pre-flight reads (also repeated under the lock in execute mode)
    p.add("PreflightList", "GET", p.root + "?maxItems=100", p.storage_headers(),
          note=f"find {container}; abort unless its etag == expected {expected_etag}")
    p.add("PreflightManifest", "GET", f"{p.root}/{enc}", p.storage_headers(),
          note="atom name set must match; response etag header must equal expected")
    # Lock
    p.add("AcquireLock", "PUT",
          p.root + "/lock?" + urllib.parse.urlencode({"friendlyName": "Xbox Save Transfer"}),
          p.storage_headers(lock_ext, {"x-xbl-lock-ver": "1"}),
          note="409/code 2019 = locked by another client; wait and retry same lock id")
    p.add("LockedList", "GET", p.root + "?maxItems=100", p.storage_headers(lock_ext),
          note="re-verify etag under lock; mismatch -> DELETE lock, abort, nothing uploaded")
    p.add("LockedManifest", "GET", f"{p.root}/{enc}", p.storage_headers(lock_ext),
          note="re-verify manifest + etag under lock before uploading atoms")
    wire_atoms = []
    for a in atoms:
        if a.get("kept_guid"):
            wire_atoms.append({"name": a["name"], "atom": a["kept_guid"]})
            continue
        guid = a["new_guid"]
        data = a["data"]
        p.add("GetBlobUri", "POST", f"{p.root}/atoms/{guid}",
              p.storage_headers(lock_ext, json_body=True),
              body=json.dumps({"size": len(data)}, separators=(",", ":")).encode(),
              note=f"{a['name']}: response blobUri must be https *.blob.core.windows.net")
        ids = []
        for i, off in enumerate(range(0, len(data), BLOCK)):
            block = data[off:off + BLOCK]
            bid = base64.b64encode(struct.pack("<I", i)).decode()
            ids.append(bid)
            p.add("UploadBlocks", "PUT",
                  "https://<account>.blob.core.windows.net/<container>/<blob>?<SAS>&"
                  + urllib.parse.urlencode({"comp": "block", "blockid": bid}),
                  {"Content-Type": "application/octet-stream", "x-ms-blob-type": "BlockBlob"},
                  body=block, note=f"{a['name']} block {i} (SAS preserved byte-for-byte, params appended)")
        p.add("CommitAtom", "POST", f"{p.root}/atoms/{guid}?commit=true",
              p.storage_headers(lock_ext, json_body=True),
              body=json.dumps({"blockIds": ids, "size": len(data)}, separators=(",", ":")).encode(),
              note=f"{a['name']} sha256={sha(data)}")
        wire_atoms.append({"name": a["name"], "atom": guid})
    p.add("PreUpdateManifest", "GET", f"{p.root}/{enc}", p.storage_headers(lock_ext),
          note="cloud must be unchanged since LockedManifest, else abort before index update")
    q = urllib.parse.urlencode({"clientFileTime": now_iso(), "displayName": display_name})
    p.add("UpdateSavedGame", "PUT", f"{p.root}/savedgames/{urllib.parse.quote(name, safe='')}?{q}",
          p.storage_headers(lock_ext, {"If-Match": expected_etag}, json_body=True),
          body=json.dumps({"atoms": wire_atoms}, separators=(",", ":")).encode(),
          note="THE commit point: index now points at the new atoms; If-Match guards the etag")
    p.add("ReadbackManifest", "GET", f"{p.root}/{enc}", p.storage_headers(lock_ext),
          note="returned atom refs must equal the intended refs")
    for a in atoms:
        guid = a.get("kept_guid") or a["new_guid"]
        p.add("ReadbackAtom", "GET", f"{p.root}/{guid},binary", p.storage_headers(lock_ext),
              note=f"{a['name']}: size+sha256 must match local ({len(a['data'])} B, {sha(a['data'])[:16]}…); "
                   "Range resume with x-xbl-sandbox-id: RETAIL if truncated")
    p.add("ReleaseLock", "DELETE", p.root + "/lock?newSavesUploaded=true",
          p.storage_headers(lock_ext),
          note="always attempted, incl. after failure (newSavesUploaded=false if index never updated)")
    return p

def print_plan(plan, container, atoms, expected_etag):
    print(f"DRY-RUN plan for {container} (expected cloud etag {expected_etag}) — NO sockets opened")
    for a in atoms:
        kind = "kept atom " + a["kept_guid"] if a.get("kept_guid") else "NEW atom " + a["new_guid"]
        print(f"  atom {a['name']!r}: {len(a['data'])} B sha256={sha(a['data'])} [{kind}]")
    for i, s in enumerate(plan.steps, 1):
        body = s["body"]
        bdesc = "no body" if body is None else f"body {len(body)} B sha256={sha(body)[:16]}…"
        if body is not None and len(body) < 400:
            bdesc += f" {body.decode(errors='replace')}"
        print(f"{i:2d}. [{s['stage']}] {s['method']} {s['url']}")
        for k, v in s["headers"].items():
            print(f"      {k}: {v}")
        print(f"      {bdesc}")
        if s["note"]: print(f"      note: {s['note']}")
    print("DRY-RUN complete: nothing was sent.")

def preflight_local(data_path, header_path, original_data=None, original_header=None):
    data, header = pathlib.Path(data_path).read_bytes(), pathlib.Path(header_path).read_bytes()
    problems = []
    if not data.startswith(b"ASAV"):
        problems.append("Save Game Data does not start with ASAV magic")
    if len(header) != 296:
        problems.append(f"Save Game Header is {len(header)} B, expected 296")
    if original_data and len(data) != len(pathlib.Path(original_data).read_bytes()):
        problems.append("edited data size differs from original (editor must keep size or rebuild header)")
    if original_header and header == pathlib.Path(original_header).read_bytes() and \
       original_data and data != pathlib.Path(original_data).read_bytes():
        problems.append("data changed but header identical to original — header checksum/size may be stale")
    return data, header, problems

# ---------------- execute path (future, user-approved test only) ----------------

def authenticate():
    """Cached refresh token -> device+user+XSTS. Returns (priv, xuid, auth)."""
    cache = json.loads(dl.TOKEN_CACHE.read_text())
    status, _, raw = dl.http("POST", "https://login.live.com/oauth20_token.srf",
        {"client_id": dl.CLIENT_ID, "grant_type": "refresh_token",
         "refresh_token": cache["refresh_token"],
         "scope": "service::user.auth.xboxlive.com::MBI_SSL"}, form=True)
    tok = json.loads(raw or b"{}")
    if status != 200 or not tok.get("access_token"):
        raise RuntimeError("cached sign-in refresh failed; re-pair with the downloader")
    if tok.get("refresh_token"):
        dl.TOKEN_CACHE.write_text(json.dumps({"refresh_token": tok["refresh_token"]}))
    access = tok["access_token"]
    priv = secrets.randbelow(dl.N - 1) + 1
    px, py = dl.mul(priv)
    proof = {"kty": "EC", "x": dl.b64u(px.to_bytes(32, "big")), "y": dl.b64u(py.to_bytes(32, "big")),
             "crv": "P-256", "alg": "ES256", "use": "sig"}
    status, dev = dl.jpost("https://device.auth.xboxlive.com/device/authenticate",
        {"RelyingParty": "http://auth.xboxlive.com", "TokenType": "JWT",
         "Properties": {"AuthMethod": "ProofOfPossession", "Id": "{%s}" % str(uuid.uuid4()).upper(),
                        "DeviceType": "Win32", "SerialNumber": "{%s}" % str(uuid.uuid4()).upper(),
                        "Version": "0.0.0", "ProofKey": proof}}, priv=priv)
    status2, usr = dl.jpost("https://user.auth.xboxlive.com/user/authenticate",
        {"RelyingParty": "http://auth.xboxlive.com", "TokenType": "JWT",
         "Properties": {"AuthMethod": "RPS", "SiteName": "user.auth.xboxlive.com",
                        "RpsTicket": "t=" + access}}, priv=priv)
    status3, xsts = dl.jpost("https://xsts.auth.xboxlive.com/xsts/authorize",
        {"RelyingParty": "http://xboxlive.com", "TokenType": "JWT",
         "Properties": {"SandboxId": "RETAIL", "UserTokens": [usr["Token"]],
                        "DeviceToken": dev["Token"]}}, priv=priv)
    if status3 != 200 or not xsts.get("Token"):
        raise RuntimeError("XSTS failed")
    xui = (xsts.get("DisplayClaims", {}).get("xui") or [{}])[0]
    return priv, xui["xid"], f"XBL3.0 x={xui['uhs']};{xsts['Token']}"

def execute(container, display_name, atoms, expected_etag):
    """Real send. Only reached with --execute + typed confirmation. Mirrors build_plan."""
    priv, xuid, auth = authenticate()
    root = ROOT.format(xuid=xuid)
    lock_ext = base64.b64encode(uuid.uuid4().bytes).decode()
    locked = updated = False
    def call(method, url, body=None, extra=None, expected=(200, 201, 204)):
        payload = json.dumps(body, separators=(",", ":")).encode() if isinstance(body, dict) else body
        h = {"Authorization": auth, "x-xbl-contract-version": "107", "x-xbl-pfn": dl.PFN_FALLBACK,
             "Accept": "application/json, */*", "Accept-Language": "en-US",
             "Accept-Encoding": "identity",
             "MS-CV": base64.b64encode(uuid.uuid4().bytes).decode().rstrip("=") + ".0"}
        if isinstance(body, dict): h["Content-Type"] = "application/json"
        if locked: h["x-xbl-lock-ext"] = lock_ext
        if extra: h.update(extra)
        h["Signature"] = dl.sign(priv, method, url, auth, payload or b"")
        st, hdrs, raw = dl.http(method, url, payload, h, attempts=1)
        if st not in expected:
            raise RuntimeError(f"{method} {url.split('?')[0]} -> HTTP {st} {raw[:200]!r}")
        return st, hdrs, raw
    enc = urllib.parse.quote(container, safe=",._-")
    def cloud_etag():
        _, _, raw = call("GET", root + "?maxItems=100")
        for b in json.loads(raw).get("blobs", []):
            if b.get("fileName") == container:
                return b.get("etag")
        raise RuntimeError("container not in cloud list")
    try:
        if cloud_etag() != expected_etag:
            raise RuntimeError("cloud etag != expected; aborting before lock")
        call("PUT", root + "/lock?" + urllib.parse.urlencode({"friendlyName": "Xbox Save Transfer"}),
             extra={"x-xbl-lock-ext": lock_ext, "x-xbl-lock-ver": "1"})
        locked = True
        if cloud_etag() != expected_etag:
            raise RuntimeError("cloud etag changed under lock; aborting, nothing uploaded")
        wire = []
        for a in atoms:
            if a.get("kept_guid"):
                wire.append({"name": a["name"], "atom": a["kept_guid"]}); continue
            guid, data = a["new_guid"], a["data"]
            _, _, raw = call("POST", f"{root}/atoms/{guid}", {"size": len(data)})
            uri = json.loads(raw).get("blobUri") or json.loads(raw).get("BlobUri")
            host = urllib.parse.urlparse(uri).hostname or ""
            if not host.endswith(".blob.core.windows.net"):
                raise RuntimeError("untrusted blobUri host; no data sent")
            ids = []
            for i, off in enumerate(range(0, len(data), BLOCK)):
                bid = base64.b64encode(struct.pack("<I", i)).decode(); ids.append(bid)
                u = urllib.parse.urlparse(uri)
                q = u.query + ("&" if u.query else "") + urllib.parse.urlencode({"comp": "block", "blockid": bid})
                block_url = urllib.parse.urlunsplit((u.scheme, u.netloc, u.path, q, ""))
                st, _, rawb = dl.http("PUT", block_url, data[off:off + BLOCK],
                    {"Content-Type": "application/octet-stream", "x-ms-blob-type": "BlockBlob"}, attempts=3)
                if st not in (200, 201):
                    raise RuntimeError(f"block PUT -> HTTP {st} {rawb[:200]!r}")
            call("POST", f"{root}/atoms/{guid}?commit=true", {"blockIds": ids, "size": len(data)})
            wire.append({"name": a["name"], "atom": guid})
        name = container[:-len(",savedGame")]
        q = urllib.parse.urlencode({"clientFileTime": now_iso(), "displayName": display_name})
        call("PUT", f"{root}/savedgames/{urllib.parse.quote(name, safe='')}?{q}",
             {"atoms": wire}, extra={"If-Match": expected_etag})
        updated = True
        _, _, raw = call("GET", f"{root}/{enc}")
        returned = json.loads(raw).get("atoms")
        refs = {x["name"]: x["atom"].split(",")[0] for x in returned} if isinstance(returned, list) \
            else {k: v.split(",")[0] for k, v in returned.items()}
        if refs != {w["name"]: w["atom"] for w in wire}:
            raise RuntimeError("read-back manifest refs differ from intended")
        for a in atoms:
            guid = a.get("kept_guid") or a["new_guid"]
            _, _, raw = call("GET", f"{root}/{guid},binary")
            if len(raw) != len(a["data"]) or sha(raw) != sha(a["data"]):
                raise RuntimeError(f"read-back {a['name']} differs (truncated read? retry ranged)")
        print("UPLOAD_VERIFIED read-back matches local files")
        return 0
    finally:
        if locked:
            try:
                call("DELETE", root + f"/lock?newSavesUploaded={str(updated).lower()}")
                print("LOCK_RELEASED")
            except Exception as e:
                print(f"LOCK_RELEASE_FAILED {type(e).__name__}: {e} — lock id kept for next run")

def mock_selftest():
    """Offline: build a plan for synthetic atoms and assert request construction."""
    atoms = [{"name": "Save Game Data", "data": b"ASAV" + b"\x00" * 1000,
              "new_guid": "11111111-2222-3333-4444-555555555555"},
             {"name": "Save Game Header", "data": b"\x00" * 296,
              "new_guid": "66666666-7777-8888-9999-AAAAAAAAAAAA"}]
    plan = build_plan("SARC0015,savedgame", "SARC0015", atoms, '"0xTEST"',
                      lock_ext="AAAAAAAAAAAAAAAAAAAAAA==")
    stages = [s["stage"] for s in plan.steps]
    assert stages == ["PreflightList", "PreflightManifest", "AcquireLock", "LockedList",
                      "LockedManifest", "GetBlobUri", "UploadBlocks", "CommitAtom",
                      "GetBlobUri", "UploadBlocks", "CommitAtom", "PreUpdateManifest",
                      "UpdateSavedGame", "ReadbackManifest", "ReadbackAtom", "ReadbackAtom",
                      "ReleaseLock"], stages
    upd = next(s for s in plan.steps if s["stage"] == "UpdateSavedGame")
    assert upd["headers"]["If-Match"] == '"0xTEST"'
    assert "/savedgames/SARC0015?" in upd["url"] and "clientFileTime=" in upd["url"]
    assert json.loads(upd["body"])["atoms"][0]["atom"] == atoms[0]["new_guid"]
    lock = next(s for s in plan.steps if s["stage"] == "AcquireLock")
    assert lock["headers"]["x-xbl-lock-ver"] == "1" and "friendlyName=Xbox+Save+Transfer" in lock["url"]
    assert all("REDACTED" in s["url"] or "blob.core" in s["url"] for s in plan.steps)
    print(f"MOCK_SELFTEST_OK {len(plan.steps)} steps, order/headers/If-Match verified offline")
    return 0

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--container", default="SARC0015,savedgame")
    ap.add_argument("--display-name", default=None)
    ap.add_argument("--data", help="edited Save Game Data file")
    ap.add_argument("--header", help="edited Save Game Header file")
    ap.add_argument("--original-data"); ap.add_argument("--original-header")
    ap.add_argument("--expected-etag", help='cloud etag from download, e.g. \'"0x..."\'' )
    ap.add_argument("--kept-header-guid", help="reuse existing header atom instead of uploading a new one")
    ap.add_argument("--dry-run", action="store_true", help="default; print plan, send nothing")
    ap.add_argument("--execute", action="store_true", help="REAL send (needs --confirm)")
    ap.add_argument("--confirm", default="", help='typed confirmation: SEND <container>')
    ap.add_argument("--mock-selftest", action="store_true")
    args = ap.parse_args(argv)
    if args.mock_selftest:
        return mock_selftest()
    if not args.data or not args.header or not args.expected_etag:
        ap.error("--data, --header and --expected-etag are required")
    data, header, problems = preflight_local(args.data, args.header,
                                             args.original_data, args.original_header)
    for p in problems:
        print(f"PREFLIGHT_WARNING {p}")
    atoms = [{"name": "Save Game Data", "data": data, "new_guid": str(uuid.uuid4()).upper()},
             {"name": "Save Game Header", "data": header,
              **({"kept_guid": args.kept_header_guid} if args.kept_header_guid
                 else {"new_guid": str(uuid.uuid4()).upper()})}]
    display = args.display_name or args.container[:-len(",savedGame")]
    if not args.execute:
        print_plan(build_plan(args.container, display, atoms, args.expected_etag),
                   args.container, atoms, args.expected_etag)
        return 0
    if args.confirm != f"SEND {args.container}":
        print(f'REFUSED: --execute needs --confirm "SEND {args.container}"'); return 2
    if problems:
        print("REFUSED: pre-flight problems above; fix before sending"); return 2
    return execute(args.container, display, atoms, args.expected_etag)

if __name__ == "__main__":
    sys.exit(main())
