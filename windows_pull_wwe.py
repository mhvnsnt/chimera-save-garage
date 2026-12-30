#!/usr/bin/env python3
"""Windows runner: GET-only pull of WWE 2K26 Thermic contents files.
— Muse Fringe. No lock, no upload, no update. Downloads manifest +
contents_file_a/b.bin, prints etag/sizes/sha256/generations, writes
encrypted bundle pull.enc (same scheme as windows_upload_wwe.py)
for artifact export. Plain save bytes never logged."""
import argparse, base64, hashlib, hmac, json, os, struct, sys
from pathlib import Path

CONTAINER = "WWE2K26,savedgame"
TITLE_ID = "2022801826"
SCID = "00000000-0000-0000-0000-0000789181a2"
PFN = "79ACB67D.WWE2K26forXSX_yn88nk35a38zw"
WANT = ["contents_file_a.bin", "contents_file_b.bin"]

def sha(b): return hashlib.sha256(b).hexdigest()

def retarget(sg):
    common = sg / "engine" / "xbox_cloud" / "common.py"
    text = common.read_text(encoding="utf-8")
    for old, new in [
        ("'2035456122'", f"'{TITLE_ID}'"),
        ("'7952987a'", "'789181a2'"),
        ("'Grand Theft Auto VI'", "'WWE 2K26'"),
        ("'RockstarGamesInc.28872443D20A7_k2ss7vbb13xte'", f"'{PFN}'"),
        ("'00000000-0000-0000-0000-00007952987a'", f"'{SCID}'"),
    ]:
        assert old in text, f"common.py constant not found: {old}"
        text = text.replace(old, new)
    common.write_text(text, encoding="utf-8")
    broker_ps1 = sg / "engine" / "xbox_cloud" / "windows" / "native_storage_broker.ps1"
    text = broker_ps1.read_text(encoding="utf-8-sig")
    assert "7952987a" in text and "2035456122" in text
    text = text.replace("7952987a", "789181a2").replace("2035456122", TITLE_ID)
    broker_ps1.write_text(text, encoding="utf-8")
    print("RETARGET_OK wwe2k26", flush=True)

def encrypt_payload(key, plain):
    nonce = os.urandom(16)
    enc_key = hmac.new(key, b"wwe2k26-enc", hashlib.sha256).digest()
    mac_key = hmac.new(key, b"wwe2k26-mac", hashlib.sha256).digest()
    ct = bytearray()
    for i in range((len(plain) + 31) // 32):
        ks = hmac.new(enc_key, nonce + struct.pack(">Q", i), hashlib.sha256).digest()
        ct += bytes(a ^ b for a, b in zip(plain[i*32:(i+1)*32], ks))
    mac = hmac.new(mac_key, nonce + bytes(ct), hashlib.sha256).digest()
    return nonce + mac + bytes(ct)

def gen_of(raw):
    # contents header: 24B, generation u32 at offset 8 (held parser)
    return struct.unpack_from("<I", raw, 8)[0] if len(raw) >= 24 else -1

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--sg", required=True); a = ap.parse_args()
    sg = Path(a.sg).resolve()
    retarget(sg); sys.path.insert(0, str(sg))
    from engine.xbox_cloud import native_bridge, discovery
    from engine.xbox_cloud.native_bridge import NativeIdentity
    from engine.xbox_cloud.storage import Storage, atoms_of
    work = Path.cwd() / "broker-data"; work.mkdir(exist_ok=True)
    scripts = sg / "engine" / "xbox_cloud" / "windows"
    broker = native_bridge.start(None, data_dir=work, scripts_dir=scripts,
                                 log=lambda m: print("BROKER_LOG", str(m)[:200], flush=True))
    print("BROKER_SIGNED_IN", bool(broker.state.get("xuid")), flush=True)
    try:
        games = discovery.discover(broker, {}); target = games[0]["target"]
        print("TARGET", target.get("name"), target.get("title_id"), flush=True)
        assert str(target.get("title_id")) == TITLE_ID
        assert str(target.get("scid", "")).lower() == SCID
        assert target.get("pfn") == PFN
        broker.close()
        broker = native_bridge.start(target, data_dir=work, scripts_dir=scripts,
                                     log=lambda m: print("BROKER_LOG", str(m)[:200], flush=True))
        identity = NativeIdentity(broker)
        storage = Storage(__import__("engine.xbox_cloud.transport", fromlist=["Transport"]).Transport(broker),
                          identity, target, lock_file=work / "locks.json")
        containers, _ = storage.list_containers()
        cont = next((c for c in containers if c.get("fileName") == CONTAINER), None)
        assert cont, "container not found"
        manifest, resp = storage.manifest(CONTAINER)
        etag = (resp.headers.get("etag") or cont.get("etag") or "").strip('"')
        print("CLOUD_ETAG", etag, flush=True)
        atoms = atoms_of(manifest)
        print("ATOM_COUNT", len(atoms), flush=True)
        for at in atoms:
            print("ATOM_LIST", at["name"], at.get("size"), flush=True)
        bundle = {"etag": etag, "atoms": [{"name": at["name"], "size": at.get("size")} for at in atoms], "files": {}}
        for name in WANT:
            at = next((x for x in atoms if x["name"] == name), None)
            assert at, f"{name} not in manifest"
            raw = storage.download(at["atom"])
            print("PULLED", name, len(raw), sha(raw), "gen", gen_of(raw), flush=True)
            bundle["files"][name] = base64.b64encode(raw).decode()
        plain = json.dumps(bundle).encode()
        key = base64.b64decode(os.environ["WWE_PULL_KEY_B64"])
        Path("pull.enc").write_bytes(encrypt_payload(key, plain))
        print("PULL_OK", len(plain), flush=True)
        return 0
    finally:
        try: broker.close()
        except Exception: pass

if __name__ == "__main__":
    try: sys.exit(main())
    except Exception as e:
        print("PULL_FAILED", type(e).__name__, str(e)[:300], flush=True); sys.exit(1)
