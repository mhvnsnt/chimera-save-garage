#!/usr/bin/env python3
"""Windows runner: upload edited CFB26 RTG-NOV27 body+header via Save Garage broker.
Payload (body+80B header, encrypted blob in this repo, key in env secret) +
expected etag/sha via env secrets only. Container
RTG-NOV27-00h19m55am-AUTOSAVE,savedgame, atoms body/displayname/header;
body+header replaced, displayname ref kept. Etag guard before and under
lock; abort (no force) on etag change or lock refusal. Read-back sha verified.
Save Garage is GTA-hardcoded, so the fresh clone's title constants and the
broker script's SCID-suffix allowlist are re-targeted to CFB26 before
anything starts; signing still happens inside the Xbox app package with
the owner's signed-in account, exactly as the proven GTA/Tekken routes."""
import argparse, base64, hashlib, os, sys, uuid
from pathlib import Path

EXPECTED_SHA = os.environ["CFB_EXPECTED_SHA"].strip()
EXPECTED_HEADER_SHA = os.environ["CFB_EXPECTED_HEADER_SHA"].strip()
EXPECTED_ETAG = os.environ["CFB_EXPECTED_ETAG"].strip().strip('"')
CONTAINER = "RTG-NOV27-00h19m55am-AUTOSAVE,savedgame"
TITLE_ID = "2118102995"
SCID = "00000000-0000-0000-0000-00007e3fafd3"
PFN = "ElectronicArtsMobile.CollegeFootball26XSX_q5ha1ztykcgvj"

def sha(b): return hashlib.sha256(b).hexdigest()

def retarget(sg):
    common = sg / "engine" / "xbox_cloud" / "common.py"
    text = common.read_text(encoding="utf-8")
    for old, new in [
        ("'2035456122'", f"'{TITLE_ID}'"),
        ("'7952987a'", "'7e3fafd3'"),
        ("'Grand Theft Auto VI'", "'EA Sports College Football 26'"),
        ("'RockstarGamesInc.28872443D20A7_k2ss7vbb13xte'", f"'{PFN}'"),
        ("'00000000-0000-0000-0000-00007952987a'", f"'{SCID}'"),
    ]:
        assert old in text, f"common.py constant not found: {old}"
        text = text.replace(old, new)
    common.write_text(text, encoding="utf-8")
    broker_ps1 = sg / "engine" / "xbox_cloud" / "windows" / "native_storage_broker.ps1"
    text = broker_ps1.read_text(encoding="utf-8-sig")
    assert "7952987a" in text and "2035456122" in text, "broker allowlist constants not found"
    text = text.replace("7952987a", "7e3fafd3").replace("2035456122", TITLE_ID)
    broker_ps1.write_text(text, encoding="utf-8")
    print("RETARGET_OK cfb26", flush=True)

def decrypt_payload(key):
    """nonce(16) + mac(32) + ciphertext; HMAC-SHA256 CTR, encrypt-then-MAC.
    Plaintext = body atom + 80-byte header atom."""
    import hashlib as _h, hmac as _hm, struct as _st
    enc_path = Path(__file__).resolve().parent / "cfb26" / "body_header_2026-12-22.enc"
    blob = enc_path.read_bytes()
    nonce, mac, ct = blob[:16], blob[16:48], blob[48:]
    enc_key = _hm.new(key, b"cfb26-enc", _h.sha256).digest()
    mac_key = _hm.new(key, b"cfb26-mac", _h.sha256).digest()
    expect = _hm.new(mac_key, nonce + ct, _h.sha256).digest()
    assert _hm.compare_digest(mac, expect), "payload MAC mismatch"
    out = bytearray()
    for i in range((len(ct) + 31) // 32):
        ks = _hm.new(enc_key, nonce + _st.pack(">Q", i), _h.sha256).digest()
        out += bytes(a ^ b for a, b in zip(ct[i*32:(i+1)*32], ks))
    return bytes(out)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--sg", required=True); a = ap.parse_args()
    sg = Path(a.sg).resolve()
    plain = decrypt_payload(base64.b64decode(os.environ["CFB_KEY_B64"]))
    data, header = plain[:-80], plain[-80:]
    assert sha(data) == EXPECTED_SHA, "payload body sha mismatch"
    assert sha(header) == EXPECTED_HEADER_SHA, "payload header sha mismatch"
    print("PAYLOAD_OK", len(data), len(header), flush=True)
    retarget(sg)
    sys.path.insert(0, str(sg))
    from engine.xbox_cloud import native_bridge, discovery
    from engine.xbox_cloud.native_bridge import NativeIdentity
    from engine.xbox_cloud.storage import Storage, atoms_of, rebuild_manifest, reference_fingerprint
    from engine.xbox_cloud.transport import Transport
    work = Path.cwd() / "broker-data"; work.mkdir(exist_ok=True)
    scripts = sg / "engine" / "xbox_cloud" / "windows"
    broker = native_bridge.start(None, data_dir=work, scripts_dir=scripts,
                                 log=lambda m: print("BROKER_LOG", str(m)[:200], flush=True))
    print("BROKER_SIGNED_IN", bool(broker.state.get("xuid")), flush=True)
    try:
        games = discovery.discover(broker, {})
        target = games[0]["target"]
        print("TARGET", target.get("name"), target.get("title_id"), target.get("scid"), target.get("pfn"), flush=True)
        assert str(target.get("title_id")) == TITLE_ID, "target title mismatch"
        assert str(target.get("scid", "")).lower() == SCID, "target scid mismatch"
        assert target.get("pfn") == PFN, "target pfn mismatch"
        broker.close()
        broker = native_bridge.start(target, data_dir=work, scripts_dir=scripts,
                                     log=lambda m: print("BROKER_LOG", str(m)[:200], flush=True))
        identity = NativeIdentity(broker)
        storage = Storage(Transport(broker), identity, target, lock_file=work / "locks.json")
        containers, _ = storage.list_containers()
        cont = next((c for c in containers if c.get("fileName") == CONTAINER), None)
        assert cont, "container not found"
        print("CONTAINERS", len(containers), "nov27_size", cont.get("size"), flush=True)
        manifest, resp = storage.manifest(CONTAINER)
        etag = (resp.headers.get("etag") or cont.get("etag") or "").strip('"')
        print("CLOUD_ETAG", etag, "EXPECTED", EXPECTED_ETAG, "MATCH", etag == EXPECTED_ETAG, flush=True)
        if etag != EXPECTED_ETAG:
            print("ABORT_ETAG_CHANGED no upload attempted", flush=True); return 2
        names = {x["name"] for x in atoms_of(manifest)}
        assert names == {"body", "displayname", "header"}, f"atoms {names}"
        locked = False; updated = False
        try:
            try:
                storage.acquire_lock(); locked = True; print("LOCK_OK", flush=True)
            except Exception as e:
                print("LOCK_FAILED", type(e).__name__, str(e)[:300],
                      "status", getattr(e, "status", None), "no force, no upload", flush=True)
                return 3
            manifest2, resp2 = storage.manifest(CONTAINER)
            etag2 = (resp2.headers.get("etag") or "").strip('"')
            print("ETAG_UNDER_LOCK", etag2, flush=True)
            if etag2 and etag2 != EXPECTED_ETAG:
                print("ABORT_ETAG_CHANGED_UNDER_LOCK", flush=True); return 2
            repl = {}
            for name, raw in (("body", data), ("header", header)):
                atom = str(uuid.uuid4()).upper()
                storage.upload_atom(atom, raw, lambda *x, **k: print("ATOM", x[0] if x else "", flush=True))
                repl[name] = {"atom": atom + ",binary", "size": len(raw)}
            intended = rebuild_manifest(manifest2, repl)
            storage.update(cont, intended, resp2.headers.get("etag") or f'"{EXPECTED_ETAG}"')
            updated = True; print("UPDATE_OK", flush=True)
            returned, rresp = storage.manifest(CONTAINER)
            new_etag = (rresp.headers.get("etag") or "").strip('"')
            print("NEW_ETAG", new_etag, flush=True)
            assert reference_fingerprint(returned) == reference_fingerprint(intended), "fingerprint mismatch"
            want = {"body": EXPECTED_SHA, "header": EXPECTED_HEADER_SHA}
            for a_ in atoms_of(returned):
                if a_["name"] in want:
                    raw = storage.download(a_["atom"])
                    print("READBACK", a_["name"], len(raw), sha(raw), flush=True)
                    assert sha(raw) == want[a_["name"]], f"readback sha mismatch {a_['name']}"
                    print("READBACK_OK", a_["name"], flush=True)
            print("UPLOAD_VERIFIED", flush=True)
            return 0
        finally:
            if locked or getattr(storage, "lock_ext", None):
                try: storage.release_lock(uploaded=updated); print("LOCK_RELEASED", flush=True)
                except Exception as e: print("LOCK_RELEASE_FAILED", type(e).__name__, flush=True)
    finally:
        try: broker.close()
        except Exception: pass

if __name__ == "__main__":
    try: sys.exit(main())
    except Exception as e:
        print("UPLOAD_FAILED", type(e).__name__, str(e)[:300], flush=True); sys.exit(1)
