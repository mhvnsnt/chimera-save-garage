#!/usr/bin/env python3
"""Build viewer/data.json from Astra XO catalogue data (GPL-3.0).

Sources (data only, no Astra/Xeno code executed):
  jazzbuzz/astraxo-gta6-save-editor (GPL-3.0)
    engine/rims/clothes_items.json  item id -> model
    engine/rims/clothes.json        style picture hashes + source/permission
    engine/rims/people.json         NPC look picture hashes
    engine/rims/tattoos.json        tattoo picture hashes + body zone
    engine/neon/named_outfits.json  named outfits (from Save Garage, GPL-3.0)
    engine/rims/outfits.json        preset outfits
    engine/rims/customs.json        XENO customs source/permission note
    engine/test_customs.json        XENO custom codes (hashes, with permission)
    engine/test_chains.json         Astra chain codes (hashes)
XENO Custom Build (build.xenoking.com) is author-owned: we use codes + credit
only, never scrape its catalogue. Permission recorded in Astra customs.json.
"""
import json, re, urllib.request, pathlib

BASE = "https://raw.githubusercontent.com/jazzbuzz/astraxo-gta6-save-editor/main/"
FILES = {
    "clothes_items": "engine/rims/clothes_items.json",
    "clothes": "engine/rims/clothes.json",
    "people": "engine/rims/people.json",
    "tattoos": "engine/rims/tattoos.json",
    "named_outfits": "engine/neon/named_outfits.json",
    "outfits": "engine/rims/outfits.json",
    "customs": "engine/rims/customs.json",
    "test_customs": "engine/test_customs.json",
    "test_chains": "engine/test_chains.json",
}

CATS = [
    ("Tops", r"^(tshirt|shirt|tanktop|hoodie|sweater|jacket|coat|bra|dress|top)"),
    ("Bottoms", r"^(pants|shorts|skirt|undies|leggings)"),
    ("Shoes", r"^shoes"),
    ("Hats & Masks", r"^(hat|mask|wrap|bandana|head)"),
    ("Glasses", r"^shades"),
    ("Jewellery", r"^(anklet|chain|necklace|bracelet|ring|earring|piercing|watch)"),
    ("Story / Special", r"^story"),
]

def category(model):
    for name, pat in CATS:
        if re.search(pat, model):
            return name
    return "Accessories"

WORDS = ["tshirt","tanktop","hoodie","sweater","jacket","bomber","shirt","dress","pants","shorts","skirt","shoes","sneakers","flipflops","sandals","boots","hat","cap","bucket","shades","glasses","mask","balaclava","bandana","chain","necklace","bracelet","anklet","ring","crewneck","cropped","casual","sports","track","cargo","jeans","dressing","medical","wrap","socks","clogs","logger","bikini","swim","swimming","undies","leggings","top","bra"]
def pretty(model):
    base = re.sub(r"_(mr1|fr1)_.*$", "", model).replace("_", "")
    out, i = [], 0
    while i < len(base):
        hit = next((w for w in sorted(WORDS, key=len, reverse=True) if base.startswith(w, i)), None)
        if hit:
            out.append(hit); i += len(hit)
        else:
            j = i + 1
            while j < len(base) and not any(base.startswith(w, j) for w in WORDS):
                j += 1
            out.append(base[i:j]); i = j
    return " ".join(out).title()

def fetch(name):
    with urllib.request.urlopen(BASE + FILES[name], timeout=60) as r:
        return json.load(r)

def main():
    src = {k: fetch(k) for k in FILES}
    wardrobe = []
    for item_id, model in sorted(src["clothes_items"].items()):
        wardrobe.append({
            "id": item_id, "model": model, "name": pretty(model),
            "who": "Jason" if "_mr1" in model else "Lucia" if "_fr1" in model else "Both",
            "cat": category(model),
        })
    tattoos = [{"id": k, "zone": src["tattoos"]["zone"].get(k, "?")}
               for k in sorted(src["tattoos"]["pics"])]
    named = [{"name": o.get("name"), "id": o.get("id"),
              "who": "Jason" if str(o.get("id", "")).startswith("j-") else "Lucia",
              "pieces": len(o.get("kits", []))}
             for o in src["named_outfits"]["outfits"]]
    presets = [{"name": o.get("name"), "id": o.get("id"),
                "who": "Jason" if o.get("character_index") == 1 else "Lucia",
                "pieces": len(o.get("kits", []))}
               for o in src["outfits"]["presets"]]
    data = {
        "meta": {
            "built_by": "Muse Fringe",
            "sources": [
                "Astra XO jazzbuzz/astraxo-gta6-save-editor GPL-3.0 (catalogue data)",
                "XENO Custom Build build.xenoking.com by XENO (codes + credit, permission via Astra)",
                "Save Garage NotHGM/save-garage GPL-3.0 (named outfits, Xbox route)",
            ],
            "xbox_route": "Pick pieces -> export builder code -> Save Garage Outfit Editor / Astra XO Xbox trial -> proven broker upload, game fully closed, read-back verify. Keep modded pieces under ~23 per character. Small-test first.",
        },
        "counts": {
            "wardrobe": len(wardrobe),
            "wardrobe_styles_with_pics": len(src["clothes"]["pics"]),
            "npc_looks": len(src["people"]["pics"]),
            "tattoos": len(tattoos),
            "named_outfits": len(named),
            "preset_outfits": len(presets),
            "xeno_custom_codes": len(src["test_customs"]["records"]),
            "astra_chain_codes": len(src["test_chains"]["records"]),
        },
        "wardrobe": wardrobe,
        "npc_looks": sorted(src["people"]["pics"].keys(), key=lambda x: (len(x), x)),
        "tattoos": tattoos,
        "named_outfits": named,
        "preset_outfits": presets,
        "xeno_custom_codes": sorted(src["test_customs"]["records"].keys()),
        "astra_chain_codes": sorted(src["test_chains"]["records"].keys()),
    }
    out = pathlib.Path(__file__).resolve().parent.parent / "viewer" / "data.json"
    out.write_text(json.dumps(data, separators=(",", ":")))
    print(json.dumps(data["counts"], indent=1), out, out.stat().st_size)

if __name__ == "__main__":
    main()
