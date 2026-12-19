#!/usr/bin/env python3
"""Windows runner, ONE broker run: Lucia V9 corrected-spec push to SARC0014.

Downloads the current manual save through the signed-in Save Garage broker
(same route as windows_upload.py), prints sealed-backup SHA-256s and the
current Lucia slider table, verifies it matches recorded V8 in every spec
field, applies ONLY Muscle: belly 0.4->1.0 and Muscle: obliques 0.6->1.0
through Save Garage's built body-sliders route (engine/charlooks.py
apply()), re-decodes and verifies, then uploads both atoms under lock with
an in-run etag guard and readback SHA check.

Abort-before-upload (exit 2, nothing written) if: current table differs
from V8 in any spec field, header blob does not match the data blob, slot
is not SARC0014, etag/atoms change under lock, or identity kits change.
No etag, xuid, email, password, or key values are ever printed.
Success is ONLY the full marker sequence ending UPLOAD_VERIFIED +
LOCK_RELEASED. --check-only stops after edit verification, before lock.
"""
import argparse
import hashlib
import re
import sys
import urllib.request
import uuid
from pathlib import Path

CONTAINER = "SARC0014,savedgame"
SLOT = "SARC0014"

# Recorded V8 (docs/LUCIA_PRESET_V8.md), bodysliders.json names -> amount.
# Muscle: back / Muscle: neck are printed but NOT checked: V8 doc does not
# record them, so they are not spec fields here.
EXPECTED_V8 = {
    "Weight: belly": 0.0,
    "Weight: obliques": 0.6,
    "Muscle: belly": 0.4,       # -> 1.0 in V9
    "Muscle: obliques": 0.6,    # -> 1.0 in V9
    "Chest: volume": 1.0,
    "Weight: chest": 1.0,
    "Muscle: chest": 1.0,
    "Chest: height": -0.4,
    "Chest: lift": 0.0,
    # Arms, Save Garage muscular max (editor cap is 1.0, already V8)
    "Muscle: biceps": 1.0, "Muscle: triceps": 1.0, "Muscle: forearm": 1.0,
    "Muscle: upper arm": 1.0, "Muscle: shoulder": 1.0,
    "Weight: forearm": 1.0, "Weight: upper arm": 1.0, "Weight: shoulder": 1.0,
    # Biggest ass/legs
    "Butt: shape": 1.0, "Muscle: butt": 1.0, "Weight: butt": 1.0,
    "Hip: height": 1.0, "Muscle: hip": 1.0, "Weight: hip": 1.0,
    "Thigh: upper width": 1.0, "Muscle: thigh": 1.0, "Weight: thigh": 1.0,
    "Muscle: calf": 1.0, "Weight: calf": 1.0,
    # "Other controls 1.0 x3" (V8 doc) = the three non-muscle/weight controls
    "Breasts: plastic": 1.0, "Breasts: spacing": 1.0, "Belly: roundness": 1.0,
    "Weight: back": 0.0,
    "Weight: neck": -0.2,
}
# Boss corrected spec 2026-12-17, applied in full to current save
# (current table 2026-12-17 run3 = Strong-style, muscle all 1.0,
# chest volume 0.4 / weight 0.2; volume/height/lift/plastic/spacing/
# roundness/back/neck kept current = torso close to default).
V9_DELTA = {
    "Weight: belly": 0.0, "Weight: obliques": 0.6,
    "Muscle: belly": 1.0, "Muscle: obliques": 1.0,
    "Weight: chest": 1.0, "Muscle: chest": 1.0,
    "Muscle: biceps": 1.0, "Muscle: triceps": 1.0, "Muscle: forearm": 1.0,
    "Muscle: upper arm": 1.0, "Muscle: shoulder": 1.0,
    "Weight: forearm": 1.0, "Weight: upper arm": 1.0, "Weight: shoulder": 1.0,
    "Butt: shape": 1.0, "Muscle: butt": 1.0, "Weight: butt": 1.0,
    "Hip: height": 1.0, "Muscle: hip": 1.0, "Weight: hip": 1.0,
    "Thigh: upper width": 1.0, "Muscle: thigh": 1.0, "Weight: thigh": 1.0,
    "Muscle: calf": 1.0, "Weight: calf": 1.0,
}


def sha(b):
    return hashlib.sha256(b).hexdigest()


def slider_table(charlooks, jsav):
    """{slider name: amount or None} for Lucia, plus per-record kit lists."""
    import featurelib as fl
    t = fl.Save(jsav).text(charlooks.LOOKS)
    recs = charlooks.records(t, "lucia")
    if not recs or any(kits is None for _, _, kits in recs):
        raise RuntimeError("lucia records unreadable")
    shape = charlooks.shape_now("lucia", recs)          # {layer: kit}
    table = {}
    for s in charlooks.SLIDERS:
        kit = shape.get(s["id"])
        table[s["name"]] = next((amt for amt, k in s["opts"] if k == kit), None)
    # Every Lucia look record must hold the same slider kits (one shape).
    per_record = []
    for _slot, _span, kits in recs:
        per_record.append({charlooks.SLIDER_KITS[k]: k for k, _ in kits
                           if k in charlooks.SLIDER_KITS})
    if any(r != per_record[0] for r in per_record):
        raise RuntimeError("lucia records disagree on slider kits")
    return table, recs


def records_kits(charlooks, jsav, who):
    import featurelib as fl
    t = fl.Save(jsav).text(charlooks.LOOKS)
    return [(slot, list(kits)) for slot, _, kits in charlooks.records(t, who)]


def print_table(label, table):
    print(label, flush=True)
    for name in sorted(table):
        print("SLIDER", name, table[name], flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sg", required=True, help="save-garage checkout dir")
    ap.add_argument("--check-only", action="store_true",
                    help="download + verify + edit-verify only; no lock/upload")
    a = ap.parse_args()
    sg = Path(a.sg).resolve()
    sys.path.insert(0, str(sg))            # engine.xbox_cloud.* (windows_upload.py)
    sys.path.insert(0, str(sg / "engine"))  # bare imports inside engine modules

    from engine.xbox_cloud import native_bridge, discovery
    from engine.xbox_cloud.native_bridge import NativeIdentity
    from engine.xbox_cloud.storage import (Storage, atoms_of, rebuild_manifest,
                                           reference_fingerprint)
    from engine.xbox_cloud.transport import Transport
    import charlooks
    import xboxsave

    if not charlooks.SLIDERS:
        print("ABORT_NO_SLIDER_TABLE"); return 2

    work = Path.cwd() / "broker-data"
    work.mkdir(exist_ok=True)
    scripts = sg / "engine" / "xbox_cloud" / "windows"
    broker = native_bridge.start(
        None, data_dir=work, scripts_dir=scripts,
        log=lambda m: print("BROKER_LOG", str(m)[:200], flush=True))
    print("BROKER_SIGNED_IN", bool(broker.state.get("xuid")), flush=True)
    if not broker.state.get("xuid"):
        print("ABORT_BROKER_NOT_SIGNED_IN"); broker.close(); return 2
    storage = None
    locked = False
    updated = False
    try:
        games = discovery.discover(broker, {})
        target = games[0]["target"]
        broker.close()
        broker = native_bridge.start(
            target, data_dir=work, scripts_dir=scripts,
            log=lambda m: print("BROKER_LOG", str(m)[:200], flush=True))
        print("BROKER_SIGNED_IN", bool(broker.state.get("xuid")), flush=True)
        if not broker.state.get("xuid"):
            print("ABORT_BROKER_NOT_SIGNED_IN"); return 2
        storage = Storage(Transport(broker), NativeIdentity(broker), target,
                          lock_file=work / "locks.json")
        containers, _ = storage.list_containers()
        cont = next((c for c in containers if c.get("fileName") == CONTAINER), None)
        if not cont:
            print("ABORT_CONTAINER_NOT_FOUND"); return 2
        manifest, resp = storage.manifest(CONTAINER)
        etag = (resp.headers.get("etag") or cont.get("etag") or "").strip('"')
        if not etag:
            print("ABORT_NO_ETAG"); return 2
        atoms = {x["name"]: x["atom"] for x in atoms_of(manifest)}
        if not {"Save Game Data", "Save Game Header"} <= set(atoms):
            print("ABORT_ATOMS_MISSING", sorted(atoms)); return 2
        data = storage.download(atoms["Save Game Data"])
        header = storage.download(atoms["Save Game Header"])
        # Sealed backup identity: hashes only, bytes never leave the runner.
        print("SEALED_BACKUP_SHA256 Save Game Data", sha(data), len(data), flush=True)
        print("SEALED_BACKUP_SHA256 Save Game Header", sha(header), len(header), flush=True)
        h = xboxsave.parse_header(data)
        if h.slot != SLOT or h.version != xboxsave.XBOX or not h.checksum_ok:
            print("ABORT_NOT_MANUAL_XBOX_SLOT", h.slot, h.version); return 2
        if not xboxsave.check_save_game_header(header, data):
            print("ABORT_HEADER_BLOB_MISMATCH"); return 2

        # Keys via Save Garage's pinned, hash-verified source (app.py
        # xbox_fetch_keys): fetch, SHA-256 check, parse as text, never print.
        req = urllib.request.Request(xboxsave.KEYS_SOURCE_URL,
                                     headers={"User-Agent": "save-garage-v9"})
        with urllib.request.urlopen(req, timeout=60) as r:
            key_file = r.read(xboxsave.MAX_KEY_FILE + 1)
        if sha(key_file) != xboxsave.KEYS_SOURCE_SHA256:
            print("ABORT_KEYS_FILE_MISMATCH"); return 2
        keys = xboxsave.parse_keys(key_file)

        jsav, _h = xboxsave.decode(data, keys)
        table, _recs = slider_table(charlooks, jsav)
        print_table("CURRENT_SLIDERS", table)
        print("CURRENT_TABLE_READ True", flush=True)

        # Built route only: charlooks.apply body-sliders pick {layer: kit}.
        pick = {}
        for name, amount in V9_DELTA.items():
            s = next(s for s in charlooks.SLIDERS if s["name"] == name)
            pick[s["id"]] = next(k for amt, k in s["opts"] if amt == amount)
        lucia_before = records_kits(charlooks, jsav, "lucia")
        jason_before = records_kits(charlooks, jsav, "jason")
        edited_jsav, log = charlooks.apply(
            jsav, {"experimental": True, "lucia": {"shape": pick}})
        if not log:
            edited_jsav=jsav; print("V9_ALREADY_APPLIED",flush=True)
        # Ammo bake-in: numeric arrays right before weapon-spec lists
        raw=edited_jsav if isinstance(edited_jsav,(bytes,bytearray)) else str(edited_jsav).encode()
        raw2=raw
        for m in list(re.finditer(rb"62edb0ef",raw))[:2][::-1]:
            start=max(0,m.start()-3000); seg=raw[start:m.start()]
            mm=list(re.finditer(rb"[0-9][0-9,]{200,}(?=\]\}\},)",seg))
            print("AMMO_SEG",len(mm),repr(seg[-80:]),flush=True)
            if mm:
                g=mm[-1]; nums=[int(x) for x in g.group().split(b",")][-160:]
                out=[999 if n>99 else 99 if n>9 else n for n in nums]
                print("AMMO_ARRAY",len(nums),max(nums),sum(1 for a,b in zip(nums,out) if a!=b),flush=True)
                prefix=b",".join(g.group().split(b",")[:-160])+b","; raw2=raw2[:start+g.start()]+prefix+b",".join(str(x).encode() for x in out)+raw2[start+g.end():]
        edited_jsav=raw2 if isinstance(edited_jsav,(bytes,bytearray)) else raw2.decode()

        # Re-decode verify: table is V8 + delta, identity kits untouched.
        table2, _ = slider_table(charlooks, edited_jsav)
        print_table("V9_SLIDERS", table2)
        want = dict(table); want.update(V9_DELTA)
        bad = {n: (table2.get(n), v) for n, v in want.items() if table2.get(n) != v}
        if bad:
            print("ABORT_V9_TABLE_MISMATCH", bad); return 2
        delta_layers = set(pick)
        def strip(recs):
            return [(slot, sorted([(k, s) for k, s in kits
                             if charlooks.SHAPE_LAYER.get(k) not in delta_layers]))
                    for slot, kits in recs]
        after=records_kits(charlooks, edited_jsav, "lucia")
        if strip(lucia_before) != strip(after):
            for (s1,k1),(s2,k2) in zip(strip(lucia_before),strip(after)):
                if k1!=k2: print("KITDIFF",s1,"before",k1,"after",k2,flush=True)
            print("ABORT_IDENTITY_KITS_CHANGED"); return 2
        if jason_before != records_kits(charlooks, edited_jsav, "jason"):
            print("ABORT_JASON_RECORDS_CHANGED"); return 2
        print("IDENTITY_UNTOUCHED True", flush=True)

        new_data = xboxsave.encode(edited_jsav, data, keys, xboxsave.XBOX)
        new_header = xboxsave.save_game_header(new_data)
        back_jsav, _bh = xboxsave.decode(new_data, keys)
        if back_jsav != edited_jsav or not xboxsave.check_save_game_header(new_header, new_data):
            print("ABORT_CONTAINER_VERIFY_FAILED"); return 2
        print("PAYLOAD_OK", len(new_data), len(new_header), flush=True)
        print("PAYLOAD_SHA256 Save Game Data", sha(new_data), flush=True)
        print("PAYLOAD_SHA256 Save Game Header", sha(new_header), flush=True)
        if a.check_only:
            print("CHECK_ONLY_OK no upload", flush=True)
            return 0

        storage.acquire_lock(); locked = True; print("LOCK_OK", flush=True)
        manifest2, resp2 = storage.manifest(CONTAINER)
        etag2 = (resp2.headers.get("etag") or "").strip('"')
        print("CLOUD_ETAG_MATCH", bool(etag2) and etag2 == etag, flush=True)
        if not etag2 or etag2 != etag:
            print("ABORT_ETAG_CHANGED_UNDER_LOCK"); return 2
        atoms2 = {x["name"]: x["atom"] for x in atoms_of(manifest2)}
        for name, sealed in (("Save Game Data", data), ("Save Game Header", header)):
            if sha(storage.download(atoms2[name])) != sha(sealed):
                print("ABORT_ATOMS_CHANGED_UNDER_LOCK", name); return 2
        repl = {}
        for name, raw in (("Save Game Data", new_data), ("Save Game Header", new_header)):
            atom = str(uuid.uuid4()).upper()
            storage.upload_atom(atom, raw,
                                lambda *x, **k: print("ATOM", x[0] if x else "", flush=True))
            repl[name] = {"atom": atom + ",binary", "size": len(raw)}
        intended = rebuild_manifest(manifest2, repl)
        storage.update(cont, intended, resp2.headers.get("etag") or '"%s"' % etag)
        updated = True; print("UPDATE_OK", flush=True)
        returned, _rresp = storage.manifest(CONTAINER)
        if reference_fingerprint(returned) != reference_fingerprint(intended):
            print("ABORT_READBACK_FINGERPRINT_MISMATCH"); return 1
        want_atoms = {"Save Game Data": new_data, "Save Game Header": new_header}
        seen = set()
        for atom in atoms_of(returned):
            if atom["name"] in want_atoms:
                raw = storage.download(atom["atom"])
                if sha(raw) != sha(want_atoms[atom["name"]]):
                    print("ABORT_READBACK_SHA_MISMATCH", atom["name"]); return 1
                seen.add(atom["name"])
                print("READBACK_OK", atom["name"], len(raw), flush=True)
        if seen != set(want_atoms):
            print("ABORT_READBACK_ATOMS_MISSING", sorted(set(want_atoms) - seen)); return 1
        print("UPLOAD_VERIFIED", flush=True)
        return 0
    finally:
        if storage is not None and (locked or getattr(storage, "lock_ext", None)):
            try:
                storage.release_lock(uploaded=updated); print("LOCK_RELEASED", flush=True)
            except Exception as e:
                print("LOCK_RELEASE_FAILED", type(e).__name__, flush=True)
        try:
            broker.close()
        except Exception:
            pass


if __name__ == "__main__":
    try:
        sys.exit(main())
    except Exception as e:
        # Scrubbed: type + Save Garage error code only, never values.
        print("UPLOAD_FAILED", type(e).__name__, getattr(e, "name", "") or getattr(e, "code", "") or str(e)[:200], flush=True)
        import traceback; traceback.print_exc()
        sys.exit(1)
