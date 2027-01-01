#!/usr/bin/env python3
"""Windows runner: upload WWE 2K26 candidate atoms via Save Garage broker.
Payload encrypted bundle in repo wwe/payload.enc, key/etag/atom-sha via env
secrets. Container WWE2K26,savedgame. Etag guard before/under lock, abort on
change. New atoms appended to manifest copying existing item shape.
Read-back sha verified per atom."""
import argparse, base64, copy, hashlib, hmac, json, os, struct, sys, uuid
from pathlib import Path

EXPECTED_ETAG = os.environ["WWE_EXPECTED_ETAG"].strip().strip('"')
ATOMS = json.loads(os.environ["WWE_ATOMS_JSON"])  # [{name,size,sha256}]
CONTAINER = "WWE2K26,savedgame"
TITLE_ID = "2022801826"
SCID = "00000000-0000-0000-0000-0000789181a2"
PFN = "79ACB67D.WWE2K26forXSX_yn88nk35a38zw"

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

def decrypt_payload(key):
    blob = (Path(__file__).resolve().parent / "wwe" / os.environ.get("WWE_PAYLOAD_FILE", "payload.enc")).read_bytes()
    nonce, mac, ct = blob[:16], blob[16:48], blob[48:]
    enc_key = hmac.new(key, b"wwe2k26-enc", hashlib.sha256).digest()
    mac_key = hmac.new(key, b"wwe2k26-mac", hashlib.sha256).digest()
    assert hmac.compare_digest(mac, hmac.new(mac_key, nonce + ct, hashlib.sha256).digest())
    out = bytearray()
    for i in range((len(ct) + 31) // 32):
        ks = hmac.new(enc_key, nonce + struct.pack(">Q", i), hashlib.sha256).digest()
        out += bytes(a ^ b for a, b in zip(ct[i*32:(i+1)*32], ks))
    return bytes(out)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--sg", required=True); a = ap.parse_args()
    sg = Path(a.sg).resolve()
    plain = b"" if EXPECTED_ETAG == "PULL_ONLY" else decrypt_payload(base64.b64decode(os.environ["WWE_KEY_B64"]))
    payloads = {}; off = 0
    for spec in ([] if EXPECTED_ETAG == "PULL_ONLY" else ATOMS):
        raw = plain[off:off+spec["size"]]; off += spec["size"]
        assert len(raw) == spec["size"] and sha(raw) == spec["sha256"], spec["name"]
        payloads[spec["name"]] = raw
    assert EXPECTED_ETAG == "PULL_ONLY" or off == len(plain)
    print("PAYLOAD_OK", len(plain), list(payloads), flush=True)
    retarget(sg); sys.path.insert(0, str(sg))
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
        games = discovery.discover(broker, {}); target = games[0]["target"]
        print("TARGET", target.get("name"), target.get("title_id"), target.get("scid"), target.get("pfn"), flush=True)
        assert str(target.get("title_id")) == TITLE_ID
        assert str(target.get("scid", "")).lower() == SCID
        assert target.get("pfn") == PFN
        broker.close()
        broker = native_bridge.start(target, data_dir=work, scripts_dir=scripts,
                                     log=lambda m: print("BROKER_LOG", str(m)[:200], flush=True))
        identity = NativeIdentity(broker)
        storage = Storage(Transport(broker), identity, target, lock_file=work / "locks.json")
        containers, _ = storage.list_containers()
        cont = next((c for c in containers if c.get("fileName") == CONTAINER), None)
        assert cont, "container not found"
        manifest, resp = storage.manifest(CONTAINER)
        etag = (resp.headers.get("etag") or cont.get("etag") or "").strip('"')
        print("CLOUD_ETAG", etag, flush=True)
        print("CLOUD_ETAG_MATCH", etag == EXPECTED_ETAG, flush=True)
        if EXPECTED_ETAG == "PULL_ONLY":
            # GET-only pull (Muse Fringe): no lock, no upload, no update.
            bundle = {"etag": etag, "atoms": [{"name": x["name"], "size": x.get("size")} for x in atoms_of(manifest)], "files": {}}
            for name in ["contents_file_a.bin", "contents_file_b.bin"]:
                at = next(x for x in atoms_of(manifest) if x["name"] == name)
                raw = storage.download(at["atom"])
                gen = struct.unpack_from("<I", raw, 8)[0]
                print("PULLED", name, len(raw), sha(raw), "gen", gen, flush=True)
                bundle["files"][name] = base64.b64encode(raw).decode()
            # Muse Fringe Dec 30/Jan 1: also pull native Showcase +
            # MyRISE careersystem/career blobs (GET-only, deduped)
            try:
                raws={n: base64.b64decode(bundle["files"][n]) for n in bundle["files"]}
                newest=max(raws.values(), key=lambda r: struct.unpack_from("<I", r, 8)[0])
                cnt=struct.unpack_from("<I", newest, 16)[0]
                recs=[]
                for i in range(cnt):
                    r=newest[24+i*96:24+(i+1)*96]
                    nm=r[:56].split(b"\0")[0].decode(errors="replace")
                    recs.append((nm, list(struct.unpack("<10I", r[56:96]))))
                for label, prefix in (("SHOWCASE", "e9812254_"),
                                      ("CAREERSYSTEM", "341eed39_"),
                                      ("CAREER", "7fe99333_")):
                    hits=[(nm, v) for nm, v in recs if nm.startswith(prefix)]
                    print(label + "_RECORDS", len(hits), flush=True)
                    if len(hits)==1:
                        nm,v=hits[0]
                        print(label + "_RECORD", nm, "blob", v[7], "off", v[8], "size", v[2], flush=True)
                        bname=f"blob_{v[7]}_00"
                        if bname in bundle["files"]:
                            print(label + "_BLOB_ALREADY_PULLED", bname, flush=True)
                            continue
                        at=next((x for x in atoms_of(manifest) if x["name"]==bname), None)
                        if at:
                            raw=storage.download(at["atom"])
                            print("PULLED", bname, len(raw), sha(raw), flush=True)
                            bundle["files"][bname]=base64.b64encode(raw).decode()
                        else:
                            print(label + "_BLOB_ATOM_MISSING", bname, flush=True)
                # Muse Fringe Jan 1 Bishop diff: tagcreate + newest CAS/image
                # rid record blobs (GET-only, deduped) to verify download append
                def rid_of(nm):
                    s=nm.split("_")[1].split("-")[3]
                    return int(s[2:4]+s[0:2],16)
                def pull_blob(bname,label):
                    if bname in bundle["files"]:
                        print(label+"_BLOB_ALREADY_PULLED", bname, flush=True); return
                    at=next((x for x in atoms_of(manifest) if x["name"]==bname), None)
                    if at:
                        raw=storage.download(at["atom"])
                        print("PULLED", bname, len(raw), sha(raw), flush=True)
                        bundle["files"][bname]=base64.b64encode(raw).decode()
                    else:
                        print(label+"_BLOB_ATOM_MISSING", bname, flush=True)
                tc=[(nm,v) for nm,v in recs if nm.endswith("bf142cc1")]
                print("TAGCREATE_RECORDS", len(tc), flush=True)
                if len(tc)==1:
                    nm,v=tc[0]
                    print("TAGCREATE_RECORD", nm, "blob", v[7], "off", v[8], "size", v[2], flush=True)
                    pull_blob(f"blob_{v[7]}_00","TAGCREATE")
                for label,suffix in (("CASNEW","06433ada"),("IMGNEW","72fd7278")):
                    hits=[(nm,v) for nm,v in recs if nm.rsplit("_",1)[-1]==suffix]
                    if hits:
                        maxrid=max(rid_of(nm) for nm,v in hits)
                        print(label+"_MAXRID", maxrid, "sets", len(hits), flush=True)
                        # all five CAS-set suffix groups for max rid + image pair
                        for nm,v in recs:
                            if rid_of(nm)==maxrid and nm.rsplit("_",1)[-1] in (
                                "06433ada","19ffacf2","7cb3740a","20e2dd32","f428b9d9",
                                "72fd7278","6d3ee2f3"):
                                print(label+"_RECORD", nm, "blob", v[7], "off", v[8], "size", v[2], flush=True)
                                pull_blob(f"blob_{v[7]}_00",label)
            except Exception as e:
                print("RECORD_BLOB_PULL_ERROR", type(e).__name__, str(e)[:300], flush=True)
            plain = json.dumps(bundle).encode()
            key = base64.b64decode(os.environ["WWE_KEY_B64"])
            nonce = os.urandom(16)
            enc_key = hmac.new(key, b"wwe2k26-enc", hashlib.sha256).digest()
            mac_key = hmac.new(key, b"wwe2k26-mac", hashlib.sha256).digest()
            ct = bytearray()
            for i in range((len(plain) + 31) // 32):
                ks = hmac.new(enc_key, nonce + struct.pack(">Q", i), hashlib.sha256).digest()
                ct += bytes(a ^ b for a, b in zip(plain[i*32:(i+1)*32], ks))
            mac = hmac.new(mac_key, nonce + bytes(ct), hashlib.sha256).digest()
            blob = base64.b64encode(nonce + mac + bytes(ct)).decode()
            chunks = [blob[i:i+8000] for i in range(0, len(blob), 8000)]
            for i, c in enumerate(chunks):
                print(f"PULL_CHUNK {i}/{len(chunks)} {c}", flush=True)
            print("PULL_OK", len(plain), flush=True)
            return 0
        if etag != EXPECTED_ETAG:
            print("ABORT_ETAG_CHANGED no upload attempted", flush=True); return 2
        locked = False; updated = False
        try:
            try:
                storage.acquire_lock(); locked = True; print("LOCK_OK", flush=True)
            except Exception as e:
                print("LOCK_FAILED", type(e).__name__, str(e)[:300], flush=True); return 3
            manifest2, resp2 = storage.manifest(CONTAINER)
            etag2 = (resp2.headers.get("etag") or "").strip('"')
            if etag2 and etag2 != EXPECTED_ETAG:
                print("ABORT_ETAG_CHANGED_UNDER_LOCK", flush=True); return 2
            existing = {x["name"] for x in atoms_of(manifest2)}
            repl = {}; new_items = []
            for name, raw in payloads.items():
                atom = str(uuid.uuid4()).upper()
                storage.upload_atom(atom, raw, lambda *x, **k: print("ATOM", x[0] if x else "", flush=True))
                if name in existing:
                    repl[name] = {"atom": atom + ",binary", "size": len(raw)}
                else:
                    new_items.append((name, atom + ",binary", len(raw)))
            intended = rebuild_manifest(manifest2, repl) if repl else copy.deepcopy(manifest2)
            if new_items:
                key = "atoms" if "atoms" in intended else "Atoms"
                raw_atoms = intended[key]
                if isinstance(raw_atoms, dict):
                    for name, atom, size in new_items: raw_atoms[name] = atom
                else:
                    template = copy.deepcopy(raw_atoms[0])
                    for name, atom, size in new_items:
                        item = copy.deepcopy(template)
                        item["name" if "name" in item else "Name"] = name
                        item["atom" if "atom" in item else "Atom"] = atom
                        item["size" if "Size" not in item else "Size"] = size
                        raw_atoms.append(item)
                atoms_of(intended)
            storage.update(cont, intended, resp2.headers.get("etag") or f'"{EXPECTED_ETAG}"')
            updated = True; print("UPDATE_OK", flush=True)
            returned, rresp = storage.manifest(CONTAINER)
            print("NEW_ETAG", (rresp.headers.get("etag") or "").strip('"'), flush=True)
            assert reference_fingerprint(returned) == reference_fingerprint(intended)
            want = {s["name"]: s["sha256"] for s in ATOMS}
            seen = set()
            for at in atoms_of(returned):
                if at["name"] in want:
                    raw = storage.download(at["atom"]); seen.add(at["name"])
                    print("READBACK", at["name"], len(raw), sha(raw), flush=True)
                    assert sha(raw) == want[at["name"]]
                    print("READBACK_OK", at["name"], flush=True)
            assert seen == set(want), seen
            print("UPLOAD_VERIFIED", flush=True); return 0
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
