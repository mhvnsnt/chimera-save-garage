#!/usr/bin/env python3
"""Audit newest save worn/hair/levels/tattoos vs stale preview profile.
Muse Fringe. Read-only."""
import sys, json, pathlib, hashlib
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT/"preview-route/pylibs")); sys.path.insert(0, str(ROOT/"save-garage-src/engine"))
import xboxsave, items, garmentnames, charlooks, levels, barber, tattoos
keys = xboxsave.parse_keys(open(ROOT/"work-inventory/keys.json","rb").read())
def read(p):
    raw = pathlib.Path(p).read_bytes(); jsav,h = xboxsave.decode(raw,keys)
    barb = {c["key"]:c["current"] for c in barber.read(jsav)["characters"]}
    tat = tattoos.read(jsav); offer={(o["who"],o["id"]):o for o in tat["offer"]}
    out={"path":str(p),"title":h.title,"sha256":hashlib.sha256(raw).hexdigest(),"chars":{}}
    for who in ("lucia","jason"):
        worn=[f"{k:08x}" for k in sorted(items.worn_kits(jsav)[who])]
        shape=charlooks.read(jsav)["characters"][who].get("shape",{})
        sliders={}
        for s in charlooks.SLIDERS:
            kit=shape.get(s["id"]); sliders[s["name"]]=([a for a,k in s["opts"] if k==kit][0] if kit else None)
        worn_tat=sorted((offer.get((who,t),{}).get("name") or t) for t,st in tat["characters"][who]["have"].items() if st.get("worn"))
        out["chars"][who]={"worn":worn,"worn_names":{k:(garmentnames.LABELS.get(k) or [None])[0] for k in worn},
            "hair":barb[who],"sliders":sliders,"tattoos_worn":worn_tat}
    out["levels"]=[{"key":c["key"],"muscle":c["levels"]["muscle"]["value"],"weight":c["weight"]["value"],"body":c["body"]["value"],"look":c["body"].get("look")} for c in levels.read(jsav)["characters"]]
    return out
if __name__=="__main__":
    for p in sys.argv[1:]:
        print(json.dumps(read(p),indent=1))
