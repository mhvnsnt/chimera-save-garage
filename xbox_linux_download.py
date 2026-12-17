#!/usr/bin/env python3
"""Headless Linux Xbox Connected Storage downloader (read-only GETs on storage).
Device-code pairing at microsoft.com/link; no password handled here.
Protocol: MSA device code -> device PoP token -> user token -> XSTS (device-bound)
-> Connected Storage containers/atoms for GTA VI. Tokens never printed/logged.
"""
import base64, hashlib
import http.client as http_client, hmac, json, os, secrets, struct, sys, time, urllib.parse, urllib.request, urllib.error, uuid, datetime, pathlib

CLIENT_ID = "0000000048183522"  # public Minecraft Bedrock Android client id, device-code capable
SCID = "00000000-0000-0000-0000-00007952987a"
TITLE_ID = "2035456122"
PFN_FALLBACK = "RockstarGamesInc.28872443D20A7_k2ss7vbb13xte"
TOKEN_CACHE = None  # set after BASE
BASE = pathlib.Path(__file__).resolve().parent
OUT = BASE / "xbox-save-backup"
STATE = BASE / "xbox_pairing_state.json"
TOKEN_CACHE = BASE / "xbox_token_cache.json"

# --- P-256 ---
P = 0xFFFFFFFF00000001000000000000000000000000FFFFFFFFFFFFFFFFFFFFFFFF
A = P - 3
B = 0x5AC635D8AA3A93E7B3EBBD55769886BC651D06B0CC53B0F63BCE3C3E27D2604B
Gx = 0x6B17D1F2E12C4247F8BCE6E563A440F277037D812DEB33A0F4A13945D898C296
Gy = 0x4FE342E2FE1A7F9B8EE7EB4A7C0F9E162BCE33576B315ECECBB6406837BF51F5
N = 0xFFFFFFFF00000000FFFFFFFFFFFFFFFFBCE6FAADA7179E84F3B9CAC2FC632551

def inv(x, m): return pow(x % m, -1, m)
def add(p1, p2):
    if p1 is None: return p2
    if p2 is None: return p1
    x1,y1 = p1; x2,y2 = p2
    if x1 == x2 and (y1 + y2) % P == 0: return None
    if p1 == p2:
        lam = (3*x1*x1 + A) * inv(2*y1, P) % P
    else:
        lam = (y2 - y1) * inv(x2 - x1, P) % P
    x3 = (lam*lam - x1 - x2) % P
    return (x3, (lam*(x1-x3) - y1) % P)
def mul(k, pt=(Gx,Gy)):
    r = None
    while k:
        if k & 1: r = add(r, pt)
        pt = add(pt, pt); k >>= 1
    return r
def b64u(b): return base64.urlsafe_b64encode(b).decode().rstrip("=")
def sign(priv, method, url, auth, body: bytes):
    ts = int((time.time() + 11644473600) * 10_000_000)
    u = urllib.parse.urlparse(url)
    path = u.path + (("?" + u.query) if u.query else "")
    data = struct.pack(">i", 1) + b"\x00" + struct.pack(">q", ts) + b"\x00" + \
        method.upper().encode() + b"\x00" + path.encode() + b"\x00" + \
        (auth or "").encode() + b"\x00" + body + b"\x00"
    z = int.from_bytes(hashlib.sha256(data).digest(), "big")
    while True:
        k = secrets.randbelow(N-1) + 1
        x, _ = mul(k)
        r = x % N
        if r == 0: continue
        s = inv(k, N) * (z + r*priv) % N
        if s == 0: continue
        break
    sig = struct.pack(">i", 1) + struct.pack(">q", ts) + r.to_bytes(32,"big") + s.to_bytes(32,"big")
    return base64.b64encode(sig).decode()

def http(method, url, body=None, headers=None, form=False, attempts=6):
    h = {"User-Agent": "XboxToLarp-Linux/1.0", "Accept": "application/json", "Accept-Encoding": "identity"}
    if headers: h.update(headers)
    data = None
    if body is not None:
        if form:
            data = urllib.parse.urlencode(body).encode()
            h["Content-Type"] = "application/x-www-form-urlencoded"
        elif isinstance(body, (dict, list)):
            data = json.dumps(body).encode()
            h["Content-Type"] = "application/json"
        else:
            data = body
    req = urllib.request.Request(url, data=data, headers=h, method=method)
    last_err = None
    for attempt in range(attempts):
        try:
            with urllib.request.urlopen(req, timeout=60) as resp:
                raw = resp.read()
                if resp.headers.get("Content-Encoding") == "gzip":
                    import gzip as _gz; raw = _gz.decompress(raw)
                return resp.status, resp.headers, raw
        except urllib.error.HTTPError as e:
            return e.code, e.headers, e.read()
        except http_client.IncompleteRead as e:
            return 206, {}, e.partial or b""
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError, http_client.HTTPException, EOFError) as e:
            last_err = e
            print(f"HTTP_RETRY {method} {url.split('?')[0]} attempt={attempt+1} err={type(e).__name__}", flush=True)
            time.sleep(min(2 * (attempt + 1), 10))
    raise last_err

def jpost(url, payload, priv=None, auth=None):
    body = json.dumps(payload).encode()
    h = {"x-xbl-contract-version": "1"}
    if auth: h["Authorization"] = auth
    if priv: h["Signature"] = sign(priv, "POST", url, auth, body)
    status, _, raw = http("POST", url, body, h)
    try: parsed = json.loads(raw or b"{}")
    except Exception: parsed = {"raw": raw[:500].decode(errors="replace")}
    return status, parsed

def save_state(d):
    STATE.write_text(json.dumps(d, indent=2))
    try: os.chmod(STATE, 0o600)
    except Exception: pass

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    access = None
    if TOKEN_CACHE.exists():
        try:
            cache = json.loads(TOKEN_CACHE.read_text())
            rt = cache.get("refresh_token")
            if rt:
                status, _, raw = http("POST", "https://login.live.com/oauth20_token.srf",
                    {"client_id": CLIENT_ID, "grant_type": "refresh_token",
                     "refresh_token": rt, "scope": "service::user.auth.xboxlive.com::MBI_SSL"}, form=True)
                tok = json.loads(raw or b"{}")
                if status == 200 and tok.get("access_token"):
                    access = tok["access_token"]
                    if tok.get("refresh_token"):
                        TOKEN_CACHE.write_text(json.dumps({"refresh_token": tok["refresh_token"]}))
                        os.chmod(TOKEN_CACHE, 0o600)
                    print("PAIRED ok (cached sign-in), authenticating Xbox Live", flush=True)
        except Exception as e:
            print(f"TOKEN_CACHE_SKIP {type(e).__name__}", flush=True)
    if access:
        return authenticate_and_download(access)
    # 1. Device code
    status, _, raw = http("POST", "https://login.live.com/oauth20_connect.srf",
        {"client_id": CLIENT_ID, "scope": "service::user.auth.xboxlive.com::MBI_SSL",
         "response_type": "device_code"}, form=True)
    dc = json.loads(raw or b"{}")
    if status != 200 or "user_code" not in dc:
        print(f"DEVICE_CODE_FAILED status={status} body={raw[:400]!r}", flush=True); return 2
    code = dc["user_code"]; device_code = dc["device_code"]
    interval = int(dc.get("interval", 5)); expires = int(dc.get("expires_in", 900))
    save_state({"status": "waiting_pairing", "user_code": code,
                "verification_uri": dc.get("verification_uri", "https://microsoft.com/link"),
                "expires_at_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "expires_in": expires})
    print(f"PAIRING_CODE {code} URL {dc.get('verification_uri','https://microsoft.com/link')} EXPIRES_IN {expires}", flush=True)
    # 2. Poll
    deadline = time.time() + expires; access = None
    while time.time() < deadline:
        time.sleep(interval)
        status, _, raw = http("POST", "https://login.live.com/oauth20_token.srf",
            {"client_id": CLIENT_ID, "grant_type": "urn:ietf:params:oauth:grant-type:device_code",
             "device_code": device_code}, form=True)
        tok = json.loads(raw or b"{}")
        if status == 200 and tok.get("access_token"):
            access = tok["access_token"]
            if tok.get("refresh_token"):
                TOKEN_CACHE.write_text(json.dumps({"refresh_token": tok["refresh_token"]}))
                try: os.chmod(TOKEN_CACHE, 0o600)
                except Exception: pass
            break
        err = tok.get("error", "")
        if err == "slow_down": interval += 5
        elif err in ("authorization_declined", "expired_token", "bad_verification_code"):
            print(f"PAIRING_FAILED {err}", flush=True)
            save_state({"status": "pairing_failed", "error": err}); return 3
    if not access:
        print("PAIRING_EXPIRED", flush=True); save_state({"status": "pairing_expired"}); return 3
    print("PAIRED ok, authenticating Xbox Live", flush=True)
    save_state({"status": "paired_authenticating"})
    return authenticate_and_download(access)

def authenticate_and_download(access):
    # 3. Device PoP token
    priv = secrets.randbelow(N-1) + 1
    px, py = mul(priv)
    proof = {"kty": "EC", "x": b64u(px.to_bytes(32,"big")), "y": b64u(py.to_bytes(32,"big")),
             "crv": "P-256", "alg": "ES256", "use": "sig"}
    status, dev = jpost("https://device.auth.xboxlive.com/device/authenticate",
        {"RelyingParty": "http://auth.xboxlive.com", "TokenType": "JWT",
         "Properties": {"AuthMethod": "ProofOfPossession", "Id": "{%s}" % str(uuid.uuid4()).upper(),
                        "DeviceType": "Win32", "SerialNumber": "{%s}" % str(uuid.uuid4()).upper(), "Version": "0.0.0", "ProofKey": proof}}, priv=priv)
    if status != 200 or not dev.get("Token"):
        print(f"DEVICE_AUTH_FAILED status={status} {str(dev)[:400]}", flush=True); return 4
    device_token = dev["Token"]
    # 4. User token
    status, usr = jpost("https://user.auth.xboxlive.com/user/authenticate",
        {"RelyingParty": "http://auth.xboxlive.com", "TokenType": "JWT",
         "Properties": {"AuthMethod": "RPS", "SiteName": "user.auth.xboxlive.com",
                        "RpsTicket": "t=" + access}}, priv=priv)
    if status != 200 or not usr.get("Token"):
        print(f"USER_AUTH_FAILED status={status} {str(usr)[:400]}", flush=True); return 4
    # 5. XSTS device-bound
    status, xsts = jpost("https://xsts.auth.xboxlive.com/xsts/authorize",
        {"RelyingParty": "http://xboxlive.com", "TokenType": "JWT",
         "Properties": {"SandboxId": "RETAIL", "UserTokens": [usr["Token"]],
                        "DeviceToken": device_token}}, priv=priv)
    if status != 200 or not xsts.get("Token"):
        print(f"XSTS_FAILED status={status} {str(xsts)[:400]}", flush=True); return 4
    xui = (xsts.get("DisplayClaims", {}).get("xui") or [{}])[0]
    xuid = xui.get("xid"); uhs = xui.get("uhs")
    if not xuid or not uhs:
        print(f"XSTS_NO_CLAIMS {str(xsts)[:300]}", flush=True); return 4
    auth = f"XBL3.0 x={uhs};{xsts['Token']}"
    print(f"XSTS ok xuid_present=yes gamertag={xui.get('gtg','?')}", flush=True)
    pfn = PFN_FALLBACK
    print("TITLEHUB skipped, PFN known", flush=True)
    # 7. Connected Storage containers (read-only)
    stamp = datetime.datetime.now().strftime("%Y%m%d-%H%M%S")
    dest = OUT / f"gta6-xbox-{stamp}"; dest.mkdir(parents=True, exist_ok=True)
    def storage_get(url, extra=None):
        last = None
        for attempt in range(10):
            h = {"Authorization": auth, "x-xbl-contract-version": "107",
                 "Accept": "application/json, */*", "Accept-Language": "en-US",
                 "Signature": sign(priv, "GET", url, auth, b"")}
            if pfn: h["x-xbl-pfn"] = pfn
            if extra: h.update(extra)
            try:
                st, hdrs, raw = http("GET", url, headers=h, attempts=1)
            except Exception as e:
                last = e; print(f"STORAGE_RETRY attempt={attempt+1} err={type(e).__name__}", flush=True)
                time.sleep(3); continue
            if st in (200, 206):
                return st, hdrs, raw
            last = (st, raw)
            print(f"STORAGE_RETRY attempt={attempt+1} http={st} body={raw[:160]!r}", flush=True)
            time.sleep(3)
        if isinstance(last, tuple):
            return last[0], {}, last[1]
        raise last
    def storage_get_ranged(url, expected):
        st, hdrs, raw = storage_get(url)
        if st != 206 or not expected or len(raw) >= expected:
            return (200 if st == 206 and expected and len(raw) >= expected else st), hdrs, raw
        out = bytearray(raw)
        print(f"PARTIAL {len(out)}/{expected}, resuming", flush=True)
        variants = [
            lambda pos: (url, {"Range": f"bytes={pos}-", "x-xbl-sandbox-id": "RETAIL"}),
            lambda pos: (url + "?sandboxId=RETAIL", {"Range": f"bytes={pos}-"}),
            lambda pos: (url, {"Range": f"bytes={pos}-"}),
        ]
        vi = 0
        for attempt in range(30):
            if len(out) >= expected: break
            u, extra = variants[vi % len(variants)](len(out))
            st, hdrs, chunk = storage_get(u, extra)
            print(f"RESUME attempt={attempt+1} variant={vi % len(variants)} http={st} chunk={len(chunk)} total={len(out)}", flush=True)
            if st in (200, 206) and chunk:
                # A 200 with full body restarts; a 206 continues.
                if st == 200 and len(chunk) >= expected:
                    return 200, hdrs, chunk
                out += chunk
            else:
                vi += 1
                time.sleep(2)
        return (200 if len(out) >= expected else 0), {}, bytes(out)
    list_url = f"https://titlestorage.xboxlive.com/connectedstorage/users/xuid({xuid})/scids/{SCID}"
    status, _, raw = storage_get(list_url)
    print(f"CONTAINERS status={status} bytes={len(raw)}", flush=True)
    (dest / "containers.json").write_bytes(raw)
    if status != 200:
        print(f"CONTAINERS_FAILED {raw[:500]!r}", flush=True)
        save_state({"status": "containers_failed", "http": status, "dest": str(dest)}); return 5
    data = json.loads(raw or b"{}")
    blobs = sorted(data.get("blobs") or [], key=lambda b: b.get("clientFileTime") or "", reverse=True)
    only = os.environ.get("ONLY_BLOB")
    if only:
        blobs = [b for b in blobs if (b.get("fileName") or "").startswith(only)]
    print(f"BLOBS count={len(blobs)}", flush=True)
    manifest = {"downloaded_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
                "scid": SCID, "title_id": TITLE_ID, "blobs": []}
    total = 0
    for b in blobs:
        fname = b.get("fileName") or ""
        if not fname: continue
        url = f"https://titlestorage.xboxlive.com/connectedstorage/users/xuid({xuid})/scids/{SCID}/{urllib.parse.quote(fname, safe=',._-')}"
        st, _, raw2 = storage_get(url)
        atoms = {}
        if st == 200:
            try:
                payload = json.loads(raw2 or b"{}")
                raw_atoms = payload.get("atoms") if isinstance(payload, dict) else None
                if isinstance(raw_atoms, dict):
                    atoms = {str(k): str(v) for k, v in raw_atoms.items()}
            except Exception as e:
                print(f"ATOMS_PARSE {fname} {e}", flush=True)
        print(f"BLOB {fname} http={st} atoms={list(atoms.keys())}", flush=True)
        bdir = dest / "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in fname)
        bdir.mkdir(exist_ok=True)
        bentry = {"file_name": fname, "display_name": b.get("displayName"), "etag": b.get("etag"),
                  "client_file_time": b.get("clientFileTime"), "size": b.get("size"), "atoms": []}
        for aname, aid in atoms.items():
            aurl = f"https://titlestorage.xboxlive.com/connectedstorage/users/xuid({xuid})/scids/{SCID}/{urllib.parse.quote(aid, safe=',._-')}"
            expected = (b.get("size") or 0) - 296 if aname == "Save Game Data" else 296
            ast, _, blob = storage_get_ranged(aurl, expected if expected and expected > 0 else None)
            safe = "".join(ch if ch.isalnum() or ch in "-_." else "_" for ch in aname)
            fpath = bdir / safe
            if ast == 200:
                fpath.write_bytes(blob); total += len(blob)
            bentry["atoms"].append({"name": aname, "atom_id": aid, "http": ast,
                                    "bytes": len(blob) if ast == 200 else 0,
                                    "sha256": hashlib.sha256(blob).hexdigest() if ast == 200 else None,
                                    "file": str(fpath.relative_to(dest)) if ast == 200 else None})
            print(f"ATOM blob={fname} name={aname} http={ast} bytes={len(blob)}", flush=True)
        manifest["blobs"].append(bentry)
    (dest / "manifest.json").write_text(json.dumps(manifest, indent=2))
    print(f"DOWNLOAD_DONE dest={dest} total_atom_bytes={total}", flush=True)
    save_state({"status": "downloaded", "dest": str(dest), "total_atom_bytes": total,
                "blobs": len(blobs)})
    return 0

if __name__ == "__main__":
    sys.exit(main())
