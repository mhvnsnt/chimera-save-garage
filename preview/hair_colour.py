#!/usr/bin/env python3
"""Apply a save hair-colour to strand-hair / hair-ribbon GLBs.

Why this exists: Save Garage assets export strand hair with the style file's
own COLOR_0 (linear strand colour; HD+ alpha = strand width). The barber
colour item in the save (e.g. Lucia afa8b4c2 "Intense Dark Brown", Jason
09002d44 "Jet Black") carries no RGB anywhere in the game files Save Garage
reads -- engine/barber.py says so plainly ("The game's colours carry no RGB
the files say plainly (the hair shader's tint isn't linked to the colour
item)") and derives an approximate swatch from the shade family in the game's
wardrobe text table (hairdata.NAMES, e.g. "Brown Dark 001" -> #3a2a20,
"Black Jet 000" -> #1c1714). The Save Garage UI likewise labels the swatches
"close to the game's colours, not exact". So the RGB values in
hair_colours.json are that documented palette: authoritative as to which
shade each colour id is, approximate as to exact RGB. Nothing better exists
in the manifest (hair_preset is the style's baked preset id, no RGB), the
barber data (names only), or the viewer JS (draws the file's own colours).

Recolour method (multiply ratio): new = old * (target_linear / median_old),
per channel, clipped to [0, 1]. The median strand lands exactly on the
target colour and per-strand shading variation (roots, highlights, balayage
spread) is preserved multiplicatively. Alpha (HD+ strand width) is untouched.

Reusable API for other lanes:
    from hair_colour import apply_hair_colour, resolve_colour, COLOURS
    stats = apply_hair_colour("in.glb", "out.glb", "afa8b4c2")
    stats = apply_hair_colour("in.glb", "out.glb", "#3a2a20")   # or (58,42,32)
Works on ribbon GLBs (COLOR_0 VEC3 float) and raw strand GLBs (COLOR_0
ubyte/ushort normalized VEC3/VEC4), stride-aware. In-place (in == out) is OK.

CLI:
    hair_colour.py build-table            # regenerate hair_colours.json
    hair_colour.py apply IN OUT COLOUR [--darken 0.3]
    hair_colour.py stats IN
"""
import json, os, struct, sys, pathlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "pylibs"))
import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
TABLE_PATH = HERE / "hair_colours.json"

SOURCE_NOTE = ("Save Garage engine/barber.py swatch() / TONES palette, derived from the "
               "shade family in the game's wardrobe text table (engine/hairdata.py NAMES); "
               "approximate RGB -- the game files carry no RGB for colour items "
               "(barber.py swatches comment; UI: 'close to the game's colours, not exact'). "
               "Names/ids: engine/barberdata.py COLOURS/BEARD_COLOURS (game shop catalogue).")


# ---------------------------------------------------------------- colour math
def srgb_to_linear(c):
    c = np.asarray(c, dtype=np.float64)
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def linear_to_srgb(c):
    c = np.clip(np.asarray(c, dtype=np.float64), 0.0, None)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def hex_to_rgb255(h):
    h = h.lstrip("#")
    return [int(h[i:i + 2], 16) for i in (0, 2, 4)]


def rgb255_to_hex(rgb):
    return "#" + "".join(f"{int(round(max(0, min(255, c)))):02x}" for c in rgb)


# ---------------------------------------------------------------- colour table
def build_colour_table():
    """All barber colours both characters (+ Jason beard colours) from Save Garage data."""
    engine = HERE.parent / "save-garage-src" / "engine"
    sys.path.insert(0, str(engine))
    import barber, barberdata as BD, hairdata
    entries = {}
    def add(cid, name, who, kind):
        sw = barber.swatch(cid)
        e = entries.setdefault(cid, {
            "id": cid, "name": name, "game_label": hairdata.NAMES.get(cid),
            "who": [], "kinds": [],
            "hex": sw[0] if sw else None,
            "highlight_hex": sw[1] if sw else None,
            "rgb_srgb": hex_to_rgb255(sw[0]) if sw else None,
            "highlight_rgb_srgb": hex_to_rgb255(sw[1]) if sw and sw[1] else None,
            "approximate": True, "source": SOURCE_NOTE})
        if who not in e["who"]:
            e["who"].append(who)
        if kind not in e["kinds"]:
            e["kinds"].append(kind)
    for who in ("lucia", "jason"):
        for cid, name in BD.COLOURS[who]:
            add(cid, name, who, "hair")
    for cid, name in BD.BEARD_COLOURS:
        add(cid, name, "jason", "beard")
    # every colour/beard-colour item in the database, sold or not (a save can wear
    # a worn-shade id the shop list doesn't carry, e.g. Jason's beard 922b201d)
    for cid in sorted(BD.ALL_COLOURS):
        if cid not in entries:
            add(cid, BD.NAMES.get(cid), "lucia", "hair")
            entries[cid]["who"] = []
    for cid in sorted(BD.ALL_BEARD_COLOURS):
        if cid not in entries:
            add(cid, BD.NAMES.get(cid), "jason", "beard")
    table = {"source": SOURCE_NOTE,
             "counts": {"lucia_hair": len(BD.COLOURS["lucia"]),
                        "jason_hair": len(BD.COLOURS["jason"]),
                        "jason_beard": len(BD.BEARD_COLOURS),
                        "unique_ids": len(entries)},
             "colours": entries}
    json.dump(table, open(TABLE_PATH, "w"), indent=1)
    return table


def _load_colours():
    if TABLE_PATH.exists():
        return json.load(open(TABLE_PATH))["colours"]
    return {}


COLOURS = _load_colours()


def resolve_colour(colour_id_or_rgb):
    """-> (rgb255 list, label). Accepts colour id, '#rrggbb', (r,g,b) 0-255 or 0-1."""
    if isinstance(colour_id_or_rgb, str):
        key = colour_id_or_rgb.lower().lstrip("#")
        if key in COLOURS and COLOURS[key]["rgb_srgb"]:
            e = COLOURS[key]
            return list(e["rgb_srgb"]), f"{key} {e['name']} {e['hex']}"
        if len(key) == 6 and all(c in "0123456789abcdef" for c in key):
            return hex_to_rgb255(key), f"#{key}"
        raise KeyError(f"unknown hair colour id {colour_id_or_rgb!r} "
                       f"(not in {TABLE_PATH.name}; run build-table)")
    rgb = list(colour_id_or_rgb)
    if len(rgb) != 3:
        raise ValueError("rgb must have 3 channels")
    if all(isinstance(c, float) and c <= 1.0 for c in rgb):
        rgb = [c * 255 for c in rgb]
    return [float(c) for c in rgb], rgb255_to_hex(rgb)


# ---------------------------------------------------------------- GLB helpers
DT = {5120: "i1", 5121: "u1", 5122: "i2", 5123: "u2", 5125: "u4", 5126: "f4"}
NC = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}


def load_glb(p):
    d = open(p, "rb").read()
    n = struct.unpack("<I", d[12:16])[0]
    g = json.loads(d[20:20 + n])
    off = 20 + n
    blen = struct.unpack("<I", d[off:off + 4])[0]
    return g, bytearray(d[off + 8:off + 8 + blen])


def save_glb(g, buf, p):
    js = json.dumps(g).encode()
    js += b" " * ((4 - len(js) % 4) % 4)
    buf = bytes(buf)
    buf += b"\0" * ((4 - len(buf) % 4) % 4)
    out = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(js) + 8 + len(buf))
    out += struct.pack("<I4s", len(js), b"JSON") + js
    out += struct.pack("<I4s", len(buf), b"BIN\0") + buf
    open(p, "wb").write(out)


def acc_read(g, buf, i):
    a = g["accessors"][i]
    bv = g["bufferViews"][a["bufferView"]]
    dt = np.dtype(DT[a["componentType"]])
    nc = NC[a["type"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", dt.itemsize * nc)
    raw = np.frombuffer(bytes(buf), dtype=np.uint8, count=stride * a["count"], offset=start)
    arr = raw.reshape(a["count"], stride)[:, :dt.itemsize * nc].copy()
    return arr.view(dt).reshape(a["count"], nc), a


def acc_write(g, buf, i, arr):
    """Stride-aware write (packed writes corrupt padded attributes, e.g. NORMAL stride 8)."""
    a = g["accessors"][i]
    bv = g["bufferViews"][a["bufferView"]]
    dt = np.dtype(DT[a["componentType"]])
    nc = NC[a["type"]]
    start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = bv.get("byteStride", dt.itemsize * nc)
    packed = np.ascontiguousarray(arr, dtype=dt).view(np.uint8).reshape(a["count"], dt.itemsize * nc)
    view = np.frombuffer(buf, dtype=np.uint8, count=stride * a["count"], offset=start)
    view = view.reshape(a["count"], stride)
    view[:, :dt.itemsize * nc] = packed


def _colour_prims(g):
    out = []
    for mesh in g.get("meshes", []):
        for prim in mesh["primitives"]:
            if "COLOR_0" in prim.get("attributes", {}):
                out.append(prim["attributes"]["COLOR_0"])
    return out


def _decode_colour(g, buf, acc_i):
    col, a = acc_read(g, buf, acc_i)
    col = col.astype(np.float64)
    if a["componentType"] == 5121:
        col /= 255.0
    elif a["componentType"] == 5123:
        col /= 65535.0
    elif col.size and col.max() > 1.01:
        col /= 255.0
    return col, a


def _encode_colour(col, a):
    if a["componentType"] == 5121:
        return np.clip(np.round(col * 255), 0, 255).astype(np.uint8)
    if a["componentType"] == 5123:
        return np.clip(np.round(col * 65535), 0, 65535).astype(np.uint16)
    return col.astype(np.float32)


def colour_stats(glb_path):
    g, buf = load_glb(glb_path)
    cols = [_decode_colour(g, buf, i)[0][:, :3] for i in _colour_prims(g)]
    if not cols:
        return {"verts": 0}
    col = np.vstack(cols)
    med = np.median(col, axis=0)
    return {"verts": int(len(col)),
            "median_linear": [round(float(c), 5) for c in med],
            "median_srgb_hex": rgb255_to_hex(linear_to_srgb(med) * 255),
            "mean_linear": [round(float(c), 5) for c in col.mean(axis=0)],
            "p90_linear": [round(float(c), 5) for c in np.percentile(col, 90, axis=0)]}


def apply_hair_colour(glb_in, glb_out, colour_id_or_rgb, darken=1.0, reference="median",
                      gamma=1.0):
    """Recolour COLOR_0 RGB of a hair/ribbon GLB to the save colour, preserving
    per-strand variation (multiply ratio). Alpha preserved. Returns stats.
    gamma < 1 compresses the strand spread toward the target (median still
    lands exactly on it): use ~0.55 when the style file's highlights belong
    to a different colour (lilac highlights under Intense Dark Brown read
    pink at gamma 1, eye-checked 2026-12-20)."""
    rgb255, label = resolve_colour(colour_id_or_rgb)
    target_linear = srgb_to_linear(np.array(rgb255) / 255.0) * float(darken)
    g, buf = load_glb(glb_in)
    prims = _colour_prims(g)
    if not prims:
        raise ValueError(f"{glb_in}: no COLOR_0 attribute to recolour")
    decoded = [_decode_colour(g, buf, i) for i in prims]
    all_rgb = np.vstack([c[:, :3] for c, _ in decoded])
    ref = np.median(all_rgb, axis=0) if reference == "median" else all_rgb.mean(axis=0)
    ratio = target_linear / np.maximum(ref, 1e-4)
    for (col, a), acc_i in zip(decoded, prims):
        if gamma == 1.0:
            col[:, :3] = np.clip(col[:, :3] * ratio, 0.0, 1.0)
        else:
            col[:, :3] = np.clip(
                target_linear * (np.maximum(col[:, :3], 0.0) / np.maximum(ref, 1e-4)) ** gamma,
                0.0, 1.0)
        acc_write(g, buf, acc_i, _encode_colour(col, a))
    save_glb(g, buf, glb_out)
    after = colour_stats(glb_out)
    return {"colour": label, "target_rgb_srgb": [round(float(c), 1) for c in rgb255],
            "target_hex": rgb255_to_hex(rgb255), "darken": darken, "gamma": gamma,
            "ratio": [round(float(c), 4) for c in ratio],
            "before_median_linear": [round(float(c), 5) for c in ref],
            "before_median_srgb_hex": rgb255_to_hex(linear_to_srgb(ref) * 255),
            "after": after}


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "build-table":
        t = build_colour_table()
        print(json.dumps(t["counts"], indent=1), "->", TABLE_PATH)
        for cid in ("afa8b4c2", "09002d44", "922b201d"):
            print(cid, t["colours"][cid]["name"], t["colours"][cid]["hex"],
                  t["colours"][cid]["game_label"])
    elif cmd == "apply":
        darken = float(sys.argv[sys.argv.index("--darken") + 1]) if "--darken" in sys.argv else 1.0
        print(json.dumps(apply_hair_colour(sys.argv[2], sys.argv[3], sys.argv[4],
                                           darken=darken), indent=1))
    elif cmd == "stats":
        print(json.dumps(colour_stats(sys.argv[2]), indent=1))
    else:
        print(__doc__)
        sys.exit(2)
