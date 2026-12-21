#!/usr/bin/env python3
"""V33 preview (NO upload): Lucia Braided locs 166fd8f7 Pastel Lilac fc93c855,
bodybuilder arms (Muscle biceps/triceps/forearm/upper arm/shoulder/neck 1.0),
Weight hip .21 butt .23 thigh .31, rest default, visor 73c480d1 OFF, outfit.
Jason Thick Wicks 75ed5138 has NO exported model: closest rendered candidates
(Tied Locs 2349f3ac main + shoulder/Straight locs, 3 Barrels) labeled NOT
Thick Wicks, Jet Black, Light Growth d1259691 (inferred stand-in model).
Uncapped girth (0.60-1.85, render_visible coefficients; old cap 1.34 ate diff).
Raster route (render_v30_hair generalized): flat diffuse, no shadows/specular.
Front/back/side full-body + torso detail + arms-default contrast.
"""
import json, math, os, pathlib, struct, subprocess, sys, textwrap
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE / "pylibs"))
import numpy as np
import render_all_hairstyles as R
from PIL import Image, ImageDraw, ImageFont

OUT = HERE / "options-2026-12-20/v33-preview"; OUT.mkdir(parents=True, exist_ok=True)
R.OUT = OUT

# slot_npz from render_jason_npc.py (defs only, as render_v30_hair.py)
src = (HERE / "options-2026-12-20/npc-hair-all/render_jason_npc.py").read_text()
head = src.split("# ---------- render batches")[0]
ns = {}
exec("import os,pathlib,sys\nsys.path.insert(0,%r);sys.path.insert(0,%r)\n"
     "import numpy as np\nimport render_all_hairstyles as R\n"
     "import current_save_preview as C\n" % (str(HERE), str(HERE / "pylibs")), ns)
exec(head[head.index("def slot_npz"):], ns); slot_npz = ns["slot_npz"]

def uncapped(regions):
    clamp = lambda v, lo, hi: max(lo, min(hi, v))
    w = lambda n: clamp(regions.get(n, 0), -1, 1)
    m = lambda n: clamp(regions.get(n, 0), 0, 1)
    p = lambda n: clamp(regions.get(n, 0), 0, 1)
    F = lambda x: clamp(x, 0.60, 1.85)
    hip = F(1 + .16*w('Weight: hip') + .10*m('Muscle: hip') + .13*p('Butt: shape') + .13*w('Weight: butt') + .09*m('Muscle: butt'))
    low = F(1 + .18*w('Weight: belly') + .10*w('Weight: obliques') + .03*m('Muscle: belly') + .03*m('Muscle: obliques'))
    waist = F(1 + .12*w('Weight: belly') + .13*w('Weight: obliques') + .02*m('Muscle: belly') + .04*m('Muscle: obliques'))
    chest = F(1 + .20*w('Chest: volume') + .13*w('Weight: chest') + .10*w('Weight: back') + .15*m('Muscle: chest') + .11*m('Muscle: back'))
    neck = F(1 + .15*w('Weight: neck') + .13*m('Muscle: neck'))
    shoulder = F(1 + .16*w('Weight: shoulder') + .16*m('Muscle: shoulder'))
    arm = F(1 + .16*w('Weight: upper arm') + .18*max(m('Muscle: upper arm'), m('Muscle: biceps'), m('Muscle: triceps')))
    fore = F(1 + .15*w('Weight: forearm') + .15*m('Muscle: forearm'))
    thigh = F(1 + .16*w('Weight: thigh') + .15*m('Muscle: thigh') + .13*p('Thigh: upper width') + .05*p('Butt: shape') + .05*w('Weight: butt'))
    calf = F(1 + .15*w('Weight: calf') + .14*m('Muscle: calf'))
    world = dict(hip=hip, lowBelly=low, waist=waist, chest=chest, neck=neck,
                 shoulder=shoulder, upperArm=arm, forearm=fore, thigh=thigh, calf=calf)
    bones = {}
    def setb(name, world_, parent):
        local = world_ / parent
        if abs(local - 1) >= 1e-3: bones[name] = {"s": [local]*3}
    setb('SKEL_Pelvis', hip, 1); setb('SKEL_Spine_Root', low, hip)
    setb('SKEL_Spine1', waist, low); setb('SKEL_Spine2', chest, waist)
    setb('SKEL_Neck0', neck, chest); setb('SKEL_Head', 1, neck)
    for s in 'LR':
        setb(f'SKEL_{s}_Clavicle', shoulder, chest); setb(f'SKEL_{s}_UpperArm', arm, shoulder)
        setb(f'SKEL_{s}_Forearm', fore, arm); setb(f'SKEL_{s}_Hand', 1, fore)
        setb(f'SKEL_{s}_Thigh', thigh, hip); setb(f'SKEL_{s}_Calf', calf, thigh)
        setb(f'SKEL_{s}_Foot', 1, calf)
    return bones, world

R.body_pose = lambda s: uncapped(s)[0]
lane, note = R.lane_a_colours(); print(lane.get("fc93c855"), lane.get("09002d44"), note)
LILAC = lane.get("fc93c855", [180, 155, 214]); JET = lane.get("09002d44", [28, 23, 20])

LUCIA_V33 = {"Butt: shape": 0.1, "Weight: hip": 0.21, "Weight: butt": 0.23,
             "Weight: thigh": 0.31, "Muscle: biceps": 1.0, "Muscle: triceps": 1.0,
             "Muscle: forearm": 1.0, "Muscle: upper arm": 1.0,
             "Muscle: shoulder": 1.0, "Muscle: neck": 1.0}
LUCIA_CONTRAST = {"Butt: shape": 0.1, "Weight: hip": 0.21, "Weight: butt": 0.23,
                  "Weight: thigh": 0.31}  # arms default (V29-like)
JASON = {}

FILES = {
 "lucia_hair": "npc/lucia/s_f_x_rr_salonbelle_00_hair.glb",
 "tied": "npc/jason/marcel_hair.glb",
 "shoulder": "npc/jason/jeremy_hair.glb",
 "straight": "npc/jason/ped_b26c2516_hair.glb",
 "barrels": "npc/jason/boobie_driver_hair.glb",
 "lightgrowth": "wardrobe/jason/hair/d1259691_01a341feb84a39ca.glb",
}
R.fetch_all(list(FILES.values()))

# raster exes: torso (stock framing) + full-body (camera pulled back)
def build_exe(name, full):
    c = R.RASTER_C
    if full:
        c = c.replace("cam[0]=0.16f; cam[1]=-1.14f; cam[2]=top-0.22f;",
                      "cam[0]=0.30f; cam[1]=-2.85f; cam[2]=top-0.82f;")
        c = c.replace("look[0]=0; look[1]=0; look[2]=top-0.30f;",
                      "look[0]=0; look[1]=0; look[2]=top-0.86f;")
        assert "-2.85f" in c
    srcp = OUT / f"_raster_{name}.c"; srcp.write_text(c)
    exe = OUT / f"_raster_{name}"
    subprocess.run(["cc", "-O3", "-o", str(exe), str(srcp), "-lm"],
                   check=True, capture_output=True)
    return exe
EXE = {"torso": build_exe("torso", False), "full": build_exe("full", True)}

def bake(who, sliders, drop_labels=()):
    R.PROFILE["chars"][who]["sliders"] = sliders
    body = R.bake_body(who)  # excludes profile hair style + visor 73c480d1
    body = dict(body)
    body["files"] = [f for f in body["files"] if f["label"] not in drop_labels]
    print(who, "files", [f["label"] for f in body["files"]],
          "girths", {k: round(v, 3) for k, v in uncapped(sliders)[1].items()})
    assert "73c480d1" not in [f["label"] for f in body["files"]], "visor present!"
    return body

def hair_npz(key, rel, slot, target, body):
    npz = str(OUT / f"_npz_{key}.npz")
    if os.path.exists(npz) and os.path.getsize(npz) > 1000:
        try:
            z=np.load(npz); _=z["pos"].shape; print(key,"npz cached"); return npz
        except Exception: os.unlink(npz)
    res = slot_npz((rel, slot, target, body["delta"], npz))
    print(key, slot, res)
    if not res.get("ok") and slot == "beard":  # try hair slot naming
        res = slot_npz((rel, "hair", target, body["delta"], npz)); print(key, "hair-slot retry", res)
    assert res.get("ok"), (key, res)
    return npz

def render(who, body, npzs, stem, views=("front", "side", "back"), framings=("full","torso")):
    if all((OUT/f"{stem}_{fr}_{v}.png").exists() for fr in framings for v in views):
        print("skip done", stem); return
    scene = R.scene_prep(who, body)
    data = open(scene, "rb").read()
    ntex, = struct.unpack_from("<i", data, 0); p = 4
    for _ in range(ntex):
        w, h = struct.unpack_from("<ii", data, p); p += 8 + w*h*4
    ntri, = struct.unpack_from("<i", data, p); p += 4; hdr_end = p - 4
    tris = np.frombuffer(data, dtype=np.float32, count=ntri*3*11, offset=p).reshape(-1, 11).copy()
    p += ntri*3*11*4; tri_tex = data[p:p+ntri*2*4]
    poss, cols, idxs, base = [], [], [], 0
    for npz in npzs:
        z = np.load(npz); poss.append(z["pos"]); cols.append(z["col"])
        idxs.append(z["idx"].astype(np.int64) + base); base += len(z["pos"])
    pos = np.concatenate(poss); col = np.concatenate(cols); idx = np.concatenate(idxs)
    for framing in framings:
        for view in views:
            deg = {"front": 0, "side": 90, "back": 180}[view]
            a = math.radians(deg); ca, sa = math.cos(a), math.sin(a)
            def rot(v):
                v = v.copy(); x, y = v[:, 0].copy(), v[:, 1].copy()
                v[:, 0] = ca*x - sa*y; v[:, 1] = sa*x + ca*y; return v
            t2 = tris.copy(); t2[:, :3] = rot(t2[:, :3]); t2[:, 3:6] = rot(t2[:, 3:6])
            sc = OUT / f"_scene_{stem}_{framing}_{view}.bin"
            with open(sc, "wb") as f:
                f.write(data[:hdr_end]); f.write(struct.pack("<i", ntri))
                f.write(t2.astype(np.float32).tobytes()); f.write(tri_tex)
            hp = rot(pos.astype(np.float64)).astype(np.float32)
            verts = np.zeros((len(hp), 11), np.float32); verts[:, :3] = hp; verts[:, 8:11] = col
            hb = str(OUT / f"_{stem}_{view}.bin")
            with open(hb, "wb") as f:
                f.write(struct.pack("<ii", len(hp), len(idx)))
                f.write(verts.tobytes()); f.write(idx.astype(np.int32).tobytes())
            png = OUT / f"{stem}_{framing}_{view}.png"; ppm = str(png) + ".ppm"
            lst = OUT / "_list.txt"; lst.write_text(f"{hb} {ppm}")
            r = subprocess.run([str(EXE[framing]), str(sc), str(body["head_top"]), str(lst)],
                               capture_output=True, text=True)
            assert r.returncode == 0 and os.path.exists(ppm), (stem, framing, view, r.stderr[-300:])
            Image.open(ppm).resize((540, 675), Image.LANCZOS).save(png); os.unlink(ppm); os.unlink(sc); os.unlink(hb)
            print("rendered", png.name)

# --- Lucia V33, then arms-default contrast (bake cache overwrites; render between)
if not all((OUT/f"lucia_v33_braidedlocs_lilac_{fr}_{v}.png").exists() for fr in ("full","torso") for v in ("front","back","side")):
    body = bake("lucia", LUCIA_V33)
    npz = hair_npz("lucia_v33", FILES["lucia_hair"], "hair", LILAC, body)
    render("lucia", body, [npz], "lucia_v33_braidedlocs_lilac")
if not (OUT/"lucia_contrast_armsdefault_torso_front.png").exists():
    body_c = bake("lucia", LUCIA_CONTRAST)
    npz_c = hair_npz("lucia_contrast", FILES["lucia_hair"], "hair", LILAC, body_c)
    render("lucia", body_c, [npz_c], "lucia_contrast_armsdefault", views=("front",))

# --- Jason: drop old Short stubble 1f9f4954, Light Growth + candidates
body_j = bake("jason", JASON, drop_labels=("1f9f4954",))
beard = hair_npz("jason_lightgrowth", FILES["lightgrowth"], "beard", JET, body_j)
cands = [("tied", "jason_cand_tiedlocs_2349f3ac"), ("shoulder", "jason_cand_shoulderlocs_46f9a75f"),
         ("straight", "jason_cand_straightlocs_a258122c"), ("barrels", "jason_cand_3barrels_7348fd6e")]
for key, stem in cands:
    hz = hair_npz(key, FILES[key], "hair", JET, body_j)
    render("jason", body_j, [hz, beard], stem,
           views=("front", "side", "back") if key == "tied" else ("front",), framings=("full","torso") if key in ("tied","shoulder") else ("torso",))

# --- labeled sheets
def font(n, bold=True):
    p = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else \
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    return ImageFont.truetype(p, n)
def cell(path, label, w=540):
    im = Image.open(path).convert("RGB").resize((w, int(675*w/540)))
    lines = textwrap.wrap(label, 38)[:4]
    bar = Image.new("RGB", (w, 26*len(lines)+12), (15, 15, 20)); d = ImageDraw.Draw(bar)
    for i, ln in enumerate(lines): d.text((10, 6+i*26), ln, fill=(255, 255, 120), font=font(21))
    out = Image.new("RGB", (w, im.height+bar.height), (30, 30, 30))
    out.paste(bar, (0, 0)); out.paste(im, (0, bar.height)); return out
def sheet(title, rows, dst):
    cells = [[cell(p, l) for p, l in row] for row in rows]
    cols = max(len(r) for r in cells); W = cols*540
    H = 96 + sum(max(c.height for c in r) for r in cells) + 80
    s = Image.new("RGB", (W, H), (25, 25, 30)); d = ImageDraw.Draw(s)
    for i, ln in enumerate(textwrap.wrap(title, 110)[:3]):
        d.text((14, 10+i*28), ln, fill=(255, 255, 255), font=font(24))
    y = 96
    for r in cells:
        for i, c in enumerate(r): s.paste(c, (i*540, y))
        y += max(c.height for c in r)
    for i, ln in enumerate(textwrap.wrap("Preview only, NO upload. NPC hair kits dropped on game load in V32 audit; sticking barber fallback was Goddess Box Braids / Skinny Box Braids. Light Growth model is an inferred stand-in and reads goatee-like. Flat diffuse raster, approximate.", 118)[:3]):
        d.text((14, y+8+i*22), ln, fill=(200, 200, 200), font=font(18, False))
    s.save(dst); print(dst, s.size)

L = "LUCIA V33 Braided locs 166fd8f7 Pastel Lilac, bodybuilder arms MAX, hip.21 butt.23 thigh.31, visor OFF"
J = "JASON NOT Thick Wicks (75ed5138 no model) - closest: Tied Locs 2349f3ac, Jet Black, Light Growth"
sheet("V33 PREVIEW full body front/back/side - Lucia braided locs Pastel Lilac + bodybuilder arms .21/.23/.31 visor off | Jason Thick Wicks has no model, Tied Locs candidate shown",
      [[(OUT/f"lucia_v33_braidedlocs_lilac_full_{v}.png", f"{L} - {v}") for v in ("front", "back", "side")],
       [(OUT/f"jason_cand_tiedlocs_2349f3ac_full_{v}.png", f"{J} - {v}") for v in ("front", "back", "side")]],
      OUT/"sheet_v33_main_full.png")
sheet("V33 PREVIEW detail torso/head + Lucia arms difference (uncapped girth: upperArm 1.00 -> 1.18, forearm 1.15, shoulder 1.16, neck 1.13; hip 1.077 thigh 1.066)",
      [[(OUT/f"lucia_v33_braidedlocs_lilac_torso_{v}.png", f"{L} - {v}") for v in ("front", "back", "side")],
       [(OUT/f"jason_cand_tiedlocs_2349f3ac_torso_{v}.png", f"{J} - {v}") for v in ("front", "back", "side")],
       [(OUT/"lucia_contrast_armsdefault_torso_front.png",
         "CONTRAST Lucia same .21/.23/.31 braided locs lilac, arms DEFAULT (V29-like) - front"),
        (OUT/"lucia_v33_braidedlocs_lilac_torso_front.png",
         "V33 Lucia bodybuilder arms MAX - front (compare left: arm/shoulder/neck girth uncapped)")]],
      OUT/"sheet_v33_detail_torso.png")
sheet("JASON Thick Wicks 75ed5138 = NO MODEL EXPORTED, never faked exact - closest rendered wicks/locs candidates, all Jet Black + Light Growth d1259691",
      [[(OUT/"jason_cand_tiedlocs_2349f3ac_torso_front.png", "CLOSEST candidate Tied Locs 2349f3ac (thick upright shoulder locs) - NOT Thick Wicks"),
        (OUT/"jason_cand_shoulderlocs_46f9a75f_torso_front.png", "Candidate shoulder length locs 46f9a75f - NOT Thick Wicks"),
        (OUT/"jason_cand_straightlocs_a258122c_torso_front.png", "Candidate Straight locs a258122c - NOT Thick Wicks"),
        (OUT/"jason_cand_3barrels_7348fd6e_torso_front.png", "Candidate 3 Barrels 7348fd6e - NOT Thick Wicks")]],
      OUT/"sheet_jason_wicks_candidates.png")

meta = {"lucia_sliders": LUCIA_V33, "lucia_girths_uncapped": uncapped(LUCIA_V33)[1],
        "contrast_sliders": LUCIA_CONTRAST, "contrast_girths_uncapped": uncapped(LUCIA_CONTRAST)[1],
        "jason_sliders": JASON, "files": FILES,
        "note": "Thick Wicks 75ed5138 no model; Light Growth d1259691 inferred stand-in (manifest confidence 0.45); NPC kits dropped on load per V32 audit; no upload"}
json.dump(meta, open(OUT/"meta.json", "w"), indent=1)
print("DONE", OUT)
