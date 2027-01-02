#!/usr/bin/env python3
"""Windows runner: upload edited save via Save Garage broker. Secrets via env only.
Tekken 8 branch when EXPECTED_DATA_SHA is the edited global1 sha: payload is the
encrypted blob in this repo + key in SAVE_HEADER_B64 secret; GTA path unchanged."""
import os as _os, sys as _sys
if _os.environ.get("EXPECTED_DATA_SHA", "").strip() == "3b77c635374157e31729554f269f250b74769af84a64cadfe091a27fb069ac2e":
    _os.environ["TEKKEN_EXPECTED_SHA"] = _os.environ["EXPECTED_DATA_SHA"]
    _os.environ["TEKKEN_EXPECTED_ETAG"] = _os.environ["EXPECTED_ETAG"]
    _os.environ["TEKKEN_KEY_B64"] = _os.environ["SAVE_HEADER_B64"]
    import runpy as _runpy, pathlib as _pl
    _sys.argv = [_sys.argv[0]] + _sys.argv[1:]
    try:
        _runpy.run_path(str(_pl.Path(__file__).resolve().parent / "windows_upload_tekken.py"), run_name="__main__")
    except SystemExit as _e:
        raise
    _sys.exit(0)
if _os.environ.get("EXPECTED_DATA_SHA", "").strip() == "af6b4a4bc6f690a69bdacfa14ceb7a2777547fba1f10cb8f93a3540fc00caa15":
    _os.environ["CFB_EXPECTED_SHA"] = _os.environ["EXPECTED_DATA_SHA"]
    _os.environ["CFB_EXPECTED_HEADER_SHA"] = _os.environ["EXPECTED_HEADER_SHA"]
    _os.environ["CFB_EXPECTED_ETAG"] = _os.environ["EXPECTED_ETAG"]
    _os.environ["CFB_KEY_B64"] = _os.environ["SAVE_HEADER_B64"]
    import runpy as _runpy, pathlib as _pl
    _sys.argv = [_sys.argv[0]] + _sys.argv[1:]
    try:
        _runpy.run_path(str(_pl.Path(__file__).resolve().parent / "windows_upload_cfb26.py"), run_name="__main__")
    except SystemExit as _e:
        raise
    _sys.exit(0)
if _os.environ.get("EXPECTED_DATA_SHA", "").strip() == "5e46d4a015fc585520cee4a2a9d22d8e570ab7c784a69fac6d7c36132d7b65d4":
    _os.environ["WWE_EXPECTED_ETAG"] = _os.environ["EXPECTED_ETAG"]
    _os.environ["WWE_KEY_B64"] = _os.environ["SAVE_HEADER_B64"]
    _os.environ["WWE_ATOMS_JSON"] = '[{"name":"blob_44_00","size":77453,"sha256":"5e46d4a015fc585520cee4a2a9d22d8e570ab7c784a69fac6d7c36132d7b65d4"},{"name":"contents_file_b.bin","size":723576,"sha256":"dcf51c85e3a151b4372161ee2c918fac553c36d372e5d01d780bdcdac78a93a6"}]'
    import runpy as _runpy, pathlib as _pl
    try:
        _runpy.run_path(str(_pl.Path(__file__).resolve().parent / "windows_upload_wwe.py"), run_name="__main__")
    except SystemExit as _e:
        raise
    _sys.exit(0)
import argparse, base64, hashlib, os, sys, uuid
from pathlib import Path

EXPECTED_DATA_SHA = os.environ["EXPECTED_DATA_SHA"]
EXPECTED_HEADER_SHA = os.environ["EXPECTED_HEADER_SHA"]
EXPECTED_ETAG = os.environ["EXPECTED_ETAG"]
# Oldest-save V2 package targets SARC0000 only; every other GTA payload stays SARC0014.
CONTAINER = "SARC0000,savedgame" if EXPECTED_DATA_SHA.strip() == "68b60b555e3a0a12238394663dfbd2bb105ad71e52468b435118471c0554fa9f" else "SARC0014,savedgame"
print("TARGET_CONTAINER", CONTAINER, flush=True)

def sha(b): return hashlib.sha256(b).hexdigest()

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--sg", required=True); a = ap.parse_args()
    sg = Path(a.sg).resolve(); sys.path.insert(0, str(sg))
    data = base64.b64decode("".join(os.environ[f"SAVE_DATA_{i:02d}"] for i in range(27)))
    header = base64.b64decode(os.environ["SAVE_HEADER_B64"])
    assert sha(data) == EXPECTED_DATA_SHA, "data sha mismatch"
    assert sha(header) == EXPECTED_HEADER_SHA, "header sha mismatch"
    print("PAYLOAD_OK", len(data), len(header), flush=True)
    from engine.xbox_cloud import native_bridge, discovery
    from engine.xbox_cloud.native_bridge import NativeIdentity
    from engine.xbox_cloud.storage import Storage, atoms_of, rebuild_manifest, reference_fingerprint
    from engine.xbox_cloud.transport import Transport
    work = Path.cwd() / "broker-data"; work.mkdir(exist_ok=True)
    scripts = sg / "engine" / "xbox_cloud" / "windows"
    broker = native_bridge.start(None, data_dir=work, scripts_dir=scripts, log=lambda m: print("BROKER_LOG", str(m)[:200], flush=True))
    print("BROKER_SIGNED_IN", bool(broker.state.get("xuid")), flush=True)
    try:
        games = discovery.discover(broker, {})
        target = games[0]["target"]
        broker.close()
        broker = native_bridge.start(target, data_dir=work, scripts_dir=scripts, log=lambda m: print("BROKER_LOG", str(m)[:200], flush=True))
        identity = NativeIdentity(broker)
        storage = Storage(Transport(broker), identity, target, lock_file=work / "locks.json")
        containers, _ = storage.list_containers()
        cont = next((c for c in containers if c.get("fileName") == CONTAINER), None)
        assert cont, "container not found"
        manifest, resp = storage.manifest(CONTAINER)
        etag = (resp.headers.get("etag") or cont.get("etag") or "").strip('"')
        print("CLOUD_ETAG_MATCH", etag == EXPECTED_ETAG, flush=True)
        if etag != EXPECTED_ETAG:
            print("ABORT_ETAG_CHANGED"); return 2
        names = {x["name"] for x in atoms_of(manifest)}
        assert {"Save Game Data", "Save Game Header"} <= names, f"atoms {names}"
        locked = False; updated = False
        try:
            storage.acquire_lock(); locked = True; print("LOCK_OK", flush=True)
            manifest2, resp2 = storage.manifest(CONTAINER)
            etag2 = (resp2.headers.get("etag") or "").strip('"')
            if etag2 and etag2 != EXPECTED_ETAG:
                print("ABORT_ETAG_CHANGED_UNDER_LOCK"); return 2
            repl = {}
            for name, raw in (("Save Game Data", data), ("Save Game Header", header)):
                atom = str(uuid.uuid4()).upper()
                storage.upload_atom(atom, raw, lambda *x, **k: print("ATOM", x[0] if x else "", flush=True))
                repl[name] = {"atom": atom + ",binary", "size": len(raw)}
            intended = rebuild_manifest(manifest2, repl)
            storage.update(cont, intended, resp2.headers.get("etag") or f'"{EXPECTED_ETAG}"')
            updated = True; print("UPDATE_OK", flush=True)
            returned, rresp = storage.manifest(CONTAINER)
            assert reference_fingerprint(returned) == reference_fingerprint(intended), "fingerprint mismatch"
            want = {"Save Game Data": data, "Save Game Header": header}
            for atom in atoms_of(returned):
                if atom["name"] in want:
                    raw = storage.download(atom["atom"])
                    assert sha(raw) == sha(want[atom["name"]]), f"readback sha mismatch {atom['name']}"
                    print("READBACK_OK", atom["name"], len(raw), flush=True)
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
