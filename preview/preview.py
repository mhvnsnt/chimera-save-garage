#!/usr/bin/env python3
"""Outfit/mask preview from Save Garage's hosted 3D models (SixNG exports).

Exact game garment/mask/hair meshes on the HD+ Lucia/Jason base, rendered
front/back/side/face in Blender Eevee BEFORE any save edit is uploaded.

Usage:
  preview.py --char jason --items 0703d646,72909e34 --out /tmp/prev
  preview.py --char lucia --items <id,id,...> --out dir [--tier hdp|hd|web]

Item ids are Save Garage catalogue ids (the same ids outfit kits use).
Pieces resolve through the assets manifest; unknown ids are reported, not
faked. Body-slider shape is NOT applied here (base body): garment/mask/hair
preview is exact-piece; slider shape remains the documented approximation
until SixNG-with-install or in-game capture. See repo doc
docs/PREVIEW_PIPELINE.md.
"""
import argparse, json, os, subprocess, sys, urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ASSETS = "https://savegarage.dev/assets3d/"
MANIFEST = os.path.join(HERE, "..", "model-renders-2026-12-17", "assets", "manifest.json")
CACHE = os.path.join(HERE, "cache")

def fetch(rel):
    dst = os.path.join(CACHE, rel.replace("/", "_"))
    if not os.path.exists(dst):
        os.makedirs(CACHE, exist_ok=True)
        print("fetch", rel)
        # curl, not urllib: Cloudflare blocks Python's HTTP fingerprint
        # (same reason Save Garage's assetgrant.py uses curl).
        subprocess.run(["curl", "-sf", "-m", "120", "-o", dst, ASSETS + rel], check=True)
    return dst

def decode(src):
    dst = src + ".dec.glb"
    if not os.path.exists(dst):
        env = dict(os.environ, PYTHONPATH=os.path.join(HERE, "pylibs"))
        subprocess.run([sys.executable, os.path.join(HERE, "decode_glb.py"), src, dst],
                       check=True, capture_output=True, text=True, env=env)
    return dst

def tier_file(entry, tier):
    if tier in entry and isinstance(entry[tier], dict):
        return entry[tier]["file"]
    return entry["file"]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--char", required=True, choices=["lucia", "jason"])
    ap.add_argument("--items", default="")
    ap.add_argument("--out", required=True)
    ap.add_argument("--tier", default="hdp", choices=["hdp", "hd", "web"])
    ap.add_argument("--no-hair", action="store_true")
    a = ap.parse_args()

    m = json.load(open(MANIFEST))
    by_item = {}
    for g in m["garments"]:
        by_item.setdefault(g["item_id"], []).append(g)

    char = m["characters"][a.char]
    files = [("base", decode(fetch(tier_file(char["base"], a.tier))))]
    if not a.no_hair and char.get("hair"):
        files.append(("hair", decode(fetch(tier_file(char["hair"], a.tier)))))
    missing = []
    for iid in [x.strip() for x in a.items.split(",") if x.strip()]:
        cands = [g for g in by_item.get(iid, []) if g["character"] == a.char] or by_item.get(iid, [])
        if not cands:
            missing.append(iid); continue
        g = cands[0]
        print(iid, g["slot"], g["kind"], tier_file(g, a.tier))
        files.append((iid, decode(fetch(tier_file(g, a.tier)))))
    if missing:
        print("NOT IN MANIFEST (not faked):", ",".join(missing))

    os.makedirs(a.out, exist_ok=True)
    spec = os.path.join(a.out, "spec.json")
    json.dump({"char": a.char, "files": files, "missing": missing}, open(spec, "w"), indent=1)
    r = subprocess.run(["blender", "-b", "--python",
                        os.path.join(HERE, "render_preview.py"), "--", spec, a.out],
                       capture_output=True, text=True)
    print(r.stdout[-3000:])
    if r.returncode != 0:
        print(r.stderr[-3000:]); sys.exit(r.returncode)
    print("renders in", a.out)

if __name__ == "__main__":
    main()
