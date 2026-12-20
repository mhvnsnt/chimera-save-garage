#!/usr/bin/env python3
"""Body options on the user's ACTUAL Lucia/Jason (current save outfit/hair/shape).

Method (only allowed route): Save Garage 1.64 bodyPose port from render_v26.py
(uniform bone scale, girth cap 0.80-1.34) vertex-baked into the prepped
current-save GLBs (bake_v26.py semantics), rendered pose-free in Blender Eevee
via render_preview.py. No combined/damped gc pose stack (crushes = noodle limbs).

Exceptions, single-delta only: bodyPose ignores Chest height / Chest lift /
Hip height, so those three MAX variants apply ONE gc pose asset
(gcbreastheight+1 / gcchestheight+1 / gchipheight+1) as a delta vs base-GLB
rest on top of the bodyPose pose. Baseline keeps those three at rest in the
preview (save values height -0.2, lift 0.2, hip 0 are NOT in baseline);
the MAX pictures are absolute max (delta amount 1.0).

Hair: lane A's preview-route/hair_colour.py (landed during this run) applied
by save colour id (Lucia afa8b4c2 Intense Dark Brown, Jason 09002d44 Jet
Black, beard 922b201d); its RGB palette is documented approximate. Ribbon
quads widened x2.2 (main hair) so 1.6mm strands read at batch TAA samples.

Tattoos: overlay textures are not in Save Garage assets; absent, not faked.
Hair ribbons are unskinned and stay at rest position (head/neck shifts small).

Shape labels: APPROXIMATE bodyPose girth presets (muscle/fat levels are not in
preview assets). All 14 Muscle sliders = M, all 12 Weight sliders = W, the 6
Shape sliders stay at Lucia's current save values. Mapping in SHAPE_LABELS.

Output: options-2026-12-20/body/ individual PNGs (uniform crop per character)
+ labeled contact sheets, baseline first in each sheet.
"""
import argparse, copy, json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import current_save_preview as C

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "options-2026-12-20" / "body-v26"
WORK = OUT / ("_work" + os.environ.get("SG_WORK_SUFFIX",""))
BLENDER = os.path.expanduser("~/workspace/tools/blender402/blender")

SHAPE6 = ["Butt: shape", "Chest: height", "Chest: lift", "Chest: volume",
          "Hip: height", "Thigh: upper width"]
MUSCLE14 = ["Muscle: back", "Muscle: belly", "Muscle: biceps", "Muscle: butt",
            "Muscle: calf", "Muscle: chest", "Muscle: forearm", "Muscle: hip",
            "Muscle: neck", "Muscle: obliques", "Muscle: shoulder",
            "Muscle: thigh", "Muscle: triceps", "Muscle: upper arm"]
WEIGHT12 = ["Weight: back", "Weight: belly", "Weight: butt", "Weight: calf",
            "Weight: chest", "Weight: forearm", "Weight: hip", "Weight: neck",
            "Weight: obliques", "Weight: shoulder", "Weight: thigh",
            "Weight: upper arm"]
OTHER3 = ["Other: control 2651eb30", "Other: control 7de8f05d",
          "Other: control b0eae798"]  # unnamed, no pose asset: list only
GC_DELTA = {"Chest: height": "gcbreastheight+1", "Chest: lift": "gcchestheight+1",
            "Hip: height": "gchipheight+1"}
SIDE_WORDS = ("butt", "belly", "chest", "thigh", "calf")

# APPROXIMATE shape-label presets: (muscle level M for all 14, weight level W for all 12)
SHAPE_LABELS = [
    ("Lean", 0.15, -0.6), ("Average", 0.30, 0.0), ("Heavy", 0.30, 0.7),
    ("Overweight", 0.15, 1.0), ("Athletic", 0.60, -0.2),
    ("Overweight Athletic", 0.60, 0.7), ("Ripped", 0.85, -0.6),
    ("Shredded", 1.00, -0.85), ("Strong", 0.85, 0.2),
    ("Heavy Strong", 0.85, 0.7), ("Overweight Strong", 0.85, 1.0),
    ("Bodybuilder", 1.00, -0.3),
]

def body_pose(regions):
    """Verbatim port of render_v26.py body_pose (Save Garage 1.64 bodyPose)."""
    clamp = lambda v, lo, hi: max(lo, min(hi, v))
    w = lambda n: clamp(regions.get(n, 0), -1, 1)
    m = lambda n: clamp(regions.get(n, 0), 0, 1)
    p = lambda n: clamp(regions.get(n, 0), 0, 1)
    F = lambda x: clamp(x, 0.80, 1.34)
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
    regions_world = dict(hip=hip, lowBelly=low, waist=waist, chest=chest, neck=neck,
                         shoulder=shoulder, upperArm=arm, forearm=fore, thigh=thigh, calf=calf)
    bones = {}
    def setb(name, world, parent):
        local = world / parent
        if abs(local - 1) >= 1e-3: bones[name] = {"s": [local]*3}
    setb('SKEL_Pelvis', hip, 1); setb('SKEL_Spine_Root', low, hip)
    setb('SKEL_Spine1', waist, low); setb('SKEL_Spine2', chest, waist)
    setb('SKEL_Neck0', neck, chest); setb('SKEL_Head', 1, neck)
    for s in 'LR':
        setb(f'SKEL_{s}_Clavicle', shoulder, chest); setb(f'SKEL_{s}_UpperArm', arm, shoulder)
        setb(f'SKEL_{s}_Forearm', fore, arm); setb(f'SKEL_{s}_Hand', 1, fore)
        setb(f'SKEL_{s}_Thigh', thigh, hip); setb(f'SKEL_{s}_Calf', calf, thigh)
        setb(f'SKEL_{s}_Foot', 1, calf)
    return bones, regions_world

# ---------- character assets (cached parse) ----------
def rest_trs(g):
    out = {}
    for nd in g["nodes"]:
        if not nd.get("name"): continue
        if "matrix" in nd:
            base = np.array(nd["matrix"]).reshape(4, 4).T
            t = base[:3, 3]; M = base[:3, :3]
            s = np.linalg.norm(M, axis=0); s[s == 0] = 1
            R = M / s
            if np.linalg.det(R) < 0: s[0] = -s[0]; R = M / s
            tr = np.trace(R)
            if tr > 0: q = np.array([R[2,1]-R[1,2], R[0,2]-R[2,0], R[1,0]-R[0,1], 1+tr])
            elif R[0,0] > R[1,1] and R[0,0] > R[2,2]: q = np.array([1+R[0,0]-R[1,1]-R[2,2], R[0,1]+R[1,0], R[0,2]+R[2,0], R[2,1]-R[1,2]])
            elif R[1,1] > R[2,2]: q = np.array([R[0,1]+R[1,0], 1+R[1,1]-R[0,0]-R[2,2], R[1,2]+R[2,1], R[0,2]-R[2,0]])
            else: q = np.array([R[0,2]+R[2,0], R[1,2]+R[2,1], 1+R[2,2]-R[0,0]-R[1,1], R[1,0]-R[0,1]])
            out[nd["name"]] = {"t": t.tolist(), "r": (q/np.linalg.norm(q)).tolist(), "s": s.tolist()}
        else:
            out[nd["name"]] = {"t": nd.get("translation", [0,0,0]),
                               "r": nd.get("rotation", [0,0,0,1]),
                               "s": nd.get("scale", [1,1,1])}
    return out

class Asset:
    """One prepped GLB, parsed once; vertex-bake many poses fast."""
    def __init__(self, entry, shared_path=None):
        self.label = entry["label"]; self.tint = entry.get("tint")
        self.src = pathlib.Path(entry["path"]); self.shared = shared_path
        g, buf = C.load_glb(self.src)
        self.g, self.buf = g, bytes(buf)
        self.skinned = any("skin" in nd for nd in g.get("nodes", []))
        if not self.skinned: return
        nodes = g["nodes"]; self.names = [nd.get("name") for nd in nodes]
        parent = np.full(len(nodes), -1, dtype=int)
        for i, nd in enumerate(nodes):
            for c in nd.get("children", []): parent[c] = i
        self.parent = parent
        depth = np.zeros(len(nodes), dtype=int)
        for i in range(len(nodes)):
            j, d = i, 0
            while parent[j] >= 0: j = parent[j]; d += 1
            depth[i] = d
        self.levels = [np.where(depth == d)[0] for d in range(depth.max() + 1)]
        self.rest_local = np.array([self._local_mat(nd) for nd in nodes])
        self.prims = []
        for nd in nodes:
            if "mesh" not in nd or "skin" not in nd: continue
            skin = g["skins"][nd["skin"]]
            ibm, _ = C.acc(g, bytearray(self.buf), skin["inverseBindMatrices"])
            ibm = np.array([m.reshape(4, 4).T for m in ibm])
            for prim in g["meshes"][nd["mesh"]]["primitives"]:
                at = prim["attributes"]
                if "JOINTS_0" not in at: continue
                for key in ("POSITION", "NORMAL"):
                    a = g["accessors"][at[key]]; bv = g["bufferViews"][a["bufferView"]]
                    assert bv.get("byteStride", 12) == 12 or key == "NORMAL", (self.src, key, bv)
                pos, _ = C.acc(g, bytearray(self.buf), at["POSITION"])
                ji, _ = C.acc(g, bytearray(self.buf), at["JOINTS_0"])
                wt, _ = C.acc(g, bytearray(self.buf), at["WEIGHTS_0"])
                wt = wt.astype(np.float64); wt = wt / np.maximum(wt.sum(1, keepdims=True), 1e-9)
                nor = None; nor_acc = None
                if "NORMAL" in at:
                    nor, na = C.acc(g, bytearray(self.buf), at["NORMAL"])
                    nor = nor.astype(np.float64)
                    if na.get("normalized") and nor.max() > 1.01: nor /= 32767.0
                    nor_acc = at["NORMAL"]
                if "indices" in prim:
                    idx, _ = C.acc(g, bytearray(self.buf), prim["indices"])
                    used = np.unique(idx[:, 0].astype(int))  # Blender drops unused verts, keeps order
                else:
                    used = np.arange(len(pos))
                self.prims.append(dict(pos=pos.astype(np.float64), ji=ji.astype(int),
                                       wt=wt, nor=nor, pos_acc=at["POSITION"],
                                       nor_acc=nor_acc, joints=np.array(skin["joints"]),
                                       ibm=ibm, used=used, node=nd.get("name")))
    @staticmethod
    def _local_mat(nd):
        if "matrix" in nd: return np.array(nd["matrix"]).reshape(4, 4).T
        return C.trs_mat(nd.get("translation", [0,0,0]), nd.get("rotation", [0,0,0,1]),
                         nd.get("scale", [1,1,1]))
    def bake_arrays(self, pose):
        """pose: name -> {t,r,s} absolute local TRS. Returns [(pos, nor)] per prim."""
        local = self.rest_local.copy()
        for i, name in enumerate(self.names):
            if name in pose:
                p = pose[name]; local[i] = C.trs_mat(p["t"], p["r"], p["s"])
        glob = np.empty_like(local)
        for lvl in self.levels:
            par = self.parent[lvl]
            root = par < 0
            glob[lvl[root]] = local[lvl[root]]
            if (~root).any():
                glob[lvl[~root]] = np.einsum("nij,njk->nik", glob[par[~root]], local[lvl[~root]])
        out = []
        for pr in self.prims:
            mats = np.einsum("nij,njk->nik", glob[pr["joints"]], pr["ibm"])
            pos, ji, wt = pr["pos"], pr["ji"], pr["wt"]
            newp = np.zeros_like(pos); newn = np.zeros_like(pr["nor"]) if pr["nor"] is not None else None
            nmats = np.linalg.inv(mats[:, :3, :3]).transpose(0, 2, 1) if newn is not None else None
            for a in range(0, len(pos), 12000):
                b = slice(a, a + 12000)
                Mk = mats[ji[b]]                       # (n,4,4,4)
                moved = np.einsum("nkij,nj->nki", Mk[:, :, :3, :3], pos[b]) + Mk[:, :, :3, 3]
                newp[b] = np.einsum("nk,nki->ni", wt[b], moved)
                if newn is not None:
                    Nk = nmats[ji[b]]
                    newn[b] = np.einsum("nk,nki->ni", wt[b],
                                        np.einsum("nkij,nj->nki", Nk, pr["nor"][b]))
            if newn is not None:
                newn /= np.maximum(np.linalg.norm(newn, axis=1, keepdims=True), 1e-9)
            out.append((newp, newn))
        return out
    def bake(self, pose, dst):
        arrays = self.bake_arrays(pose)
        g = copy.deepcopy(self.g); buf = bytearray(self.buf)
        def write(acc_i, arr):
            # stride-aware (C.acc_write corrupts strided NORMAL accessors)
            a = g["accessors"][acc_i]; bv = g["bufferViews"][a["bufferView"]]
            start = bv.get("byteOffset", 0) + a.get("byteOffset", 0)
            row = arr.dtype.itemsize * arr.shape[1]
            stride = bv.get("byteStride", row)
            if stride == row:
                b = np.ascontiguousarray(arr).tobytes(); buf[start:start + len(b)] = b
            else:
                view = np.frombuffer(buf, dtype=np.uint8,
                                     count=stride * len(arr), offset=start)
                view = view.reshape(len(arr), stride)
                view[:, :row] = np.ascontiguousarray(arr).view(np.uint8).reshape(len(arr), row)
        for pr, (newp, newn) in zip(self.prims, arrays):
            write(pr["pos_acc"], newp.astype(np.float32))
            if newn is not None:
                na = g["accessors"][pr["nor_acc"]]
                if na.get("normalized") and na["componentType"] in (5120, 5121, 5122, 5123):
                    _scale = {5120:127, 5121:127, 5122:32767, 5123:32767}[na["componentType"]]
                    _dt = {5120:np.int8, 5121:np.uint8, 5122:np.int16, 5123:np.uint16}[na["componentType"]]
                    write(pr["nor_acc"],
                          np.clip(newn * _scale, -_scale, _scale).astype(_dt))
                else:
                    write(pr["nor_acc"], newn.astype(np.float32))
        for mesh in g["meshes"]:
            for prim in mesh["primitives"]:
                prim["attributes"].pop("TANGENT", None)
        C.save_glb(g, buf, dst)

def recolour_hair(src, dst, colour_id, widen=1.0):
    """Lane A hair_colour.py by save colour id + optional ribbon widening."""
    import hair_colour
    stats = hair_colour.apply_hair_colour(str(src), str(dst), colour_id)
    print("hair colour", src, stats["colour"], stats["target_hex"], flush=True)
    if widen != 1.0:
        g, buf = C.load_glb(dst); buf = bytearray(buf)
        for mesh in g["meshes"]:
            for prim in mesh["primitives"]:
                if "indices" not in prim: continue
                pos, _ = C.acc(g, buf, prim["attributes"]["POSITION"])
                pos = pos.astype(np.float64)
                idx, _ = C.acc(g, buf, prim["indices"]); idx = idx[:, 0].astype(int)
                quads = idx[:len(idx) // 6 * 6].reshape(-1, 6)
                # ribbon quad verts order from hair_ribbons: a-side,a+side,b+side,b-side
                v = quads[:, [0, 1, 2, 5]]
                p = pos[v]                                   # (q,4,3)
                ca = (p[:, 0] + p[:, 1]) / 2; cb = (p[:, 2] + p[:, 3]) / 2
                newp = pos.copy()
                newp[v[:, 0]] = ca + (p[:, 0] - ca) * widen
                newp[v[:, 1]] = ca + (p[:, 1] - ca) * widen
                newp[v[:, 2]] = cb + (p[:, 2] - cb) * widen
                newp[v[:, 3]] = cb + (p[:, 3] - cb) * widen
                C.acc_write(g, buf, prim["attributes"]["POSITION"], newp.astype(np.float32))
                # decimate ribbon quads 1-in-3 (hair import/render dominates
                # CPU+memory; widened strands keep coverage). Named defect.
                keep = quads[::3].reshape(-1)
                ia = g["accessors"][prim["indices"]]
                dt = {5123: np.uint16, 5125: np.uint32}[ia["componentType"]]
                C.acc_write(g, buf, prim["indices"], keep.astype(dt).reshape(-1, 1))
                ia["count"] = len(keep)
        C.save_glb(g, buf, dst)
    return dst

class Char:
    def __init__(self, who):
        self.who = who
        spec = json.load(open(HERE / "current-save" / f"{who}_spec.json"))
        # save hair colour ids (profile.json): Lucia Intense Dark Brown,
        # Jason Jet Black, Jason beard Intense Jet Black
        colour_ids = {"cdb118a2": "afa8b4c2", "2e50b2e8": "afa8b4c2",
                      "5305781b": "afa8b4c2", "8b49eecc": "09002d44",
                      "1f9f4954": "922b201d"}
        main_hair = {"cdb118a2", "8b49eecc"}
        self.assets = []
        for entry in spec["files"]:
            shared = None
            if entry["path"].endswith("_hair.glb"):
                dst = WORK / f"{who}_{entry['label']}_hair_recoloured.glb"
                if not dst.exists():
                    recolour_hair(entry["path"], dst, colour_ids[entry["label"]],
                                  widen=3.0 if entry["label"] in main_hair else 1.0)
                shared = dst
            self.assets.append(Asset(entry, shared))
        base = [a for a in self.assets if a.label == "base"][0]
        self.rest = rest_trs(base.g)
    def pose_for(self, sliders, gc_slider=None):
        bones, world = body_pose(sliders)
        pose = {}
        for name, x in bones.items():
            r = self.rest.get(name, {"t": [0,0,0], "r": [0,0,0,1], "s": [1,1,1]})
            pose[name] = {"t": r["t"], "r": r["r"], "s": x["s"]}  # absolute s, bake_v26 semantics
        if gc_slider:
            poses = C.MANIFEST["characters"][self.who]["poses"]
            pj = json.load(open(C.fetch(poses[GC_DELTA[gc_slider]]["file"])))["bones"]
            for name, x in pj.items():
                rest = self.rest.get(name)
                if rest is None: continue
                cur = pose.get(name, rest)
                # single delta vs rest, amount 1.0 = absolute max; keep bodyPose scale if set
                t = (np.array(rest["t"]) + (np.array(x["t"]) - np.array(rest["t"]))).tolist()
                rq = np.array(rest["r"]); xq = np.array(x["r"])
                if np.dot(rq, xq) < 0: xq = -xq
                q = xq / np.linalg.norm(xq)  # amount 1.0
                s = cur["s"] if name in pose else x["s"]
                pose[name] = {"t": t, "r": q.tolist(), "s": s}
        return pose, world
    def render(self, variant, sliders, views, gc_slider=None, force=False):
        name = variant["id"]
        outs = [OUT / f"{name}_{v}.png" for v in views]
        if all(p.exists() for p in outs) and not force:
            print("skip (exists)", name, flush=True); return
        pose, world = self.pose_for(sliders, gc_slider)
        variant["world_girths"] = {k: round(v, 3) for k, v in world.items()}
        vdir = WORK / name; vdir.mkdir(parents=True, exist_ok=True)
        files = []
        for a in self.assets:
            if a.shared is not None:
                files.append({"label": a.label, "path": str(a.shared), "tint": a.tint})
            elif a.skinned:
                dst = vdir / f"{a.label}.glb"; a.bake(pose, dst)
                files.append({"label": a.label, "path": str(dst), "tint": a.tint})
            else:
                files.append({"label": a.label, "path": str(a.src), "tint": a.tint})
        sp = {"char": name, "files": files}
        spath = vdir / "spec.json"; json.dump(sp, open(spath, "w"), indent=1)
        env = dict(os.environ, SG_VIEWS=",".join(views), SG_RES="640")
        t0 = time.time()
        r = subprocess.run([BLENDER, "-b", "--python", str(HERE / "render_preview.py"),
                            "--", str(spath), str(OUT)],
                           capture_output=True, text=True, env=env)
        ok = [l for l in r.stdout.splitlines() if "RENDERED" in l or "BOUNDS" in l]
        print(name, f"{time.time()-t0:.0f}s", ok, flush=True)
        if r.returncode or len([l for l in ok if "RENDERED" in l]) != len(views):
            print(r.stdout[-2000:], r.stderr[-2000:]); raise SystemExit(f"render failed {name}")
        shutil.rmtree(vdir)  # baked GLBs regenerable; keep disk swept
    def render_batch(self, variants):
        """One Blender session for all variants of this character (import once,
        swap baked coords per variant; render_body_batch.py). Baseline first."""
        variants = sorted(variants, key=lambda v: 0 if v["id"].endswith("_baseline") else 1)
        bdir = WORK / f"batch_{self.who}"; bdir.mkdir(parents=True, exist_ok=True)
        ranges, total = [], 0
        for a in self.assets:
            if a.skinned:
                for pr in a.prims:
                    ranges.append(dict(label=a.label, node=pr["node"], start=total,
                                       count=len(pr["used"])))
                    total += len(pr["used"])
        cache = WORK / f"arrays_{self.who}_all.npz"
        if cache.exists():
            d = np.load(cache); pos_all, nor_all = d["pos"], d["nor"]
            assert pos_all.shape == (len(variants), total, 3), pos_all.shape
            for v in variants:
                _, world = self.pose_for(v["sliders"], v.get("gc"))
                v["world_girths"] = {k: round(x, 3) for k, x in world.items()}
            print("loaded baked array cache", cache, flush=True)
        else:
            pos_all = np.zeros((len(variants), total, 3), np.float32)
            nor_all = np.zeros((len(variants), total, 3), np.float32)
            for vi, v in enumerate(variants):
                pose, world = self.pose_for(v["sliders"], v.get("gc"))
                v["world_girths"] = {k: round(x, 3) for k, x in world.items()}
                off = 0
                for a in self.assets:
                    if not a.skinned: continue
                    for pr, (newp, newn) in zip(a.prims, a.bake_arrays(pose)):
                        used = pr["used"]
                        pos_all[vi, off:off + len(used)] = newp[used]
                        if newn is not None: nor_all[vi, off:off + len(used)] = newn[used]
                        off += len(used)
                print("baked", v["id"], flush=True)
            np.savez(cache, pos=pos_all, nor=nor_all)
        # baseline baked GLBs for import (reused across chunks)
        base_pose, _ = self.pose_for(variants[0]["sliders"], variants[0].get("gc"))
        files = []
        for a in self.assets:
            if a.shared is not None:
                files.append({"label": a.label, "path": str(a.shared), "tint": a.tint})
            elif a.skinned:
                dst = bdir / f"{a.label}.glb"; a.bake(base_pose, dst)
                files.append({"label": a.label, "path": str(dst), "tint": a.tint})
            else:
                files.append({"label": a.label, "path": str(a.src), "tint": a.tint})
        # chunked Blender sessions (12 variants) with retry: OOM/load spikes
        # from parallel lanes must not lose all progress; existing PNGs skipped.
        env = dict(os.environ, SG_RES="640")
        _chunks = os.environ.get("SG_CHUNKS","")
        for ci in range(0, len(variants), 6):
            if _chunks and ci not in [int(x) for x in _chunks.split(",")]: continue
            chunk = variants[ci:ci + 6]
            if all((OUT / f"{v['id']}_{view}.png").exists()
                   for v in chunk for view in v["views"]):
                print(self.who, "chunk", ci, "already rendered", flush=True); continue
            rows = [0] + list(range(ci, ci + len(chunk))) if ci else list(range(len(chunk)))
            npz = bdir / f"arrays_{ci}.npz"
            np.savez(npz, pos=pos_all[rows], nor=nor_all[rows])
            batch = dict(files=files, npz=str(npz), ranges=ranges, baseline_index=0,
                         variants=[dict(id=v["id"], views=v["views"],
                                        array_index=(0 if ci == 0 and k == 0 else
                                                     (k + 1 if ci else k)))
                                   for k, v in enumerate(chunk)])
            bpath = bdir / f"batch_{ci}.json"; json.dump(batch, open(bpath, "w"), indent=1)
            for attempt in range(1, 13):
                t0 = time.time()
                r = subprocess.run([BLENDER, "-b", "--python", str(HERE / "render_body_batch.py"),
                                    "--", str(bpath), str(OUT)],
                                   capture_output=True, text=True, env=env)
                print(self.who, "chunk", ci, "attempt", attempt, f"{time.time()-t0:.0f}s",
                      "rc", r.returncode, flush=True)
                print("\n".join(l for l in r.stdout.splitlines()
                                if l.startswith(("MAP", "BOUNDS", "RENDERED", "SKIP", "BATCH"))),
                      flush=True)
                if r.returncode == 0 and "BATCH DONE" in r.stdout:
                    break
                print(r.stdout[-1500:], r.stderr[-1500:], flush=True)
                if attempt == 12:
                    raise SystemExit(f"batch render failed {self.who} chunk {ci} (work kept in {bdir})")
                time.sleep(60)
        shutil.rmtree(bdir)

def slug(s):
    return re.sub(r"[^a-z0-9]+", "_", s.lower()).strip("_")

def fmt(v):
    return f"{v:g}"

def build_variants():
    # Baseline = uploaded V26 rebased sliders (user approved 2026-12-20)
    table = json.load(open(HERE.parent / "edit-package-v26-rebased-lucia-2026-12-20" / "slider_table.json"))
    lucia_cur = {k: v for k, v in table["new_sliders"].items()
                 if not k.startswith("Other:")}
    def cur(name): return lucia_cur.get(name, 0.0)
    variants = []  # dict: id, who, sliders, views, label, sheet, gc
    variants.append(dict(id="lucia_baseline", who="lucia", sliders=dict(lucia_cur),
                         views=["front", "back", "side", "face"], sheet=None,
                         label="BASELINE V26 UPLOAD - her outfit/hair, V26 sliders"))
    for group, names, sheet in (("shape", SHAPE6, "sheet_sliders_shape6"),
                                ("muscle", MUSCLE14, "sheet_sliders_muscle14"),
                                ("weight", WEIGHT12, "sheet_sliders_weight12")):
        for name in names:
            s = dict(lucia_cur); s[name] = 1.0
            views = ["front", "back"] + (["side"] if any(w in name.lower() for w in SIDE_WORDS) else [])
            already = cur(name) >= 1.0
            variants.append(dict(
                id=f"lucia_slider_{slug(name)}_max", who="lucia", sliders=s, views=views,
                sheet=sheet, gc=name if name in GC_DELTA else None,
                label=f"{name} = MAX 1.0 (was {fmt(cur(name))})" + (" ALREADY MAX / no change" if already else "")))
    for label, mlev, wlev in SHAPE_LABELS:
        s = dict(lucia_cur)
        for n in MUSCLE14: s[n] = mlev
        for n in WEIGHT12: s[n] = wlev
        variants.append(dict(
            id=f"lucia_shape_{slug(label)}", who="lucia", sliders=s,
            views=["front", "back"], sheet="sheet_shape_labels",
            label=f"{label} APPROXIMATE (muscle {fmt(mlev)}, weight {fmt(wlev)})"))
    jason_opts = [
        ("muscle_all_max", {n: 1.0 for n in MUSCLE14}, "Muscle ALL = MAX 1.0"),
        ("weight_all_max", {n: 1.0 for n in WEIGHT12}, "Weight ALL = MAX 1.0"),
        ("butt_shape_max", {"Butt: shape": 1.0}, "Butt: shape = MAX 1.0"),
        ("chest_volume_max", {"Chest: volume": 1.0}, "Chest: volume = MAX 1.0"),
        ("thigh_upper_width_max", {"Thigh: upper width": 1.0}, "Thigh: upper width = MAX 1.0"),
        ("neck_muscle_weight_max", {"Muscle: neck": 1.0, "Weight: neck": 1.0},
         "Neck muscle+weight = MAX 1.0"),
    ]
    variants.append(dict(id="jason_baseline", who="jason", sliders={},
                         views=["front", "back", "side", "face"], sheet="sheet_jason",
                         label="JASON BASELINE - his current save outfit/hair, sliders default"))
    for vid, s, label in jason_opts:
        variants.append(dict(id=f"jason_{vid}", who="jason", sliders=s,
                             views=["front", "back"], sheet="sheet_jason", label=f"Jason {label}"))
    return variants, lucia_cur

# ---------- contact sheets ----------
def crop_box(paths):
    from PIL import Image
    box = None
    for p in paths:
        im = np.asarray(Image.open(p).convert("RGB")).astype(int)
        bg = im[0, 0]
        mask = np.abs(im - bg).max(2) > 14
        ys, xs = np.where(mask)
        b = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1)
        box = b if box is None else (min(box[0], b[0]), min(box[1], b[1]),
                                     max(box[2], b[2]), max(box[3], b[3]))
    pad = 12
    return (max(0, box[0] - pad), max(0, box[1] - pad),
            min(640, box[2] + pad), min(640, box[3] + pad))

def make_sheets(variants, lucia_cur):
    from PIL import Image, ImageDraw, ImageFont
    font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 21)
    font_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 25)
    font_t = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
    boxes = {}
    for who in ("lucia", "jason"):
        paths = [OUT / f"{v['id']}_{view}.png" for v in variants if v["who"] == who
                 for view in v["views"]]
        boxes[who] = crop_box([p for p in paths if p.exists()])
        print(who, "crop", boxes[who])
    # uniform-crop individual PNGs in place (same box per character = comparable)
    for v in variants:
        for view in v["views"]:
            p = OUT / f"{v['id']}_{view}.png"
            im = Image.open(p)
            if im.size == (640, 640):
                im.crop(boxes[v["who"]]).save(p)
    baseline = {v["who"]: v for v in variants if v["id"].endswith("_baseline")}
    titles = {
        "sheet_sliders_shape6": "Lucia SHAPE sliders at MAX (one at a time, rest = V26 upload)",
        "sheet_sliders_muscle14": "Lucia MUSCLE sliders at MAX (one at a time, rest = V26 upload)",
        "sheet_sliders_weight12": "Lucia WEIGHT sliders at MAX (one at a time, rest = V26 upload)",
        "sheet_shape_labels": "Lucia body shape labels APPROXIMATE (girth presets, not exact game levels)",
        "sheet_jason": "Jason baseline + key options at MAX (his outfit/hair, sliders default otherwise)",
    }
    notes = ("Front | Back per cell. Baseline first. Her outfit/hair from current save; "
             "hair recoloured dark brown (approx). Tattoos absent (not in preview assets). "
             "bodyPose girth preview, not exact game blend.")
    for sheet, title in titles.items():
        members = [v for v in variants if v.get("sheet") == sheet]
        if sheet != "sheet_jason":
            members = [baseline["lucia"]] + members
        cell_h_img, label_h, cols = 430, 62, 3
        # cell width from cropped aspect (front+back)
        sample = Image.open(OUT / f"{members[0]['id']}_front.png")
        iw = int(sample.width * cell_h_img / sample.height)
        cell_w = iw * 2 + 8
        rows = (len(members) + cols - 1) // cols
        head_h = 118
        W = cols * cell_w + (cols + 1) * 10
        H = head_h + rows * (cell_h_img + label_h + 10) + 10
        canvas = Image.new("RGB", (W, H), (24, 24, 28))
        d = ImageDraw.Draw(canvas)
        d.text((14, 10), title, font=font_t, fill=(255, 255, 255))
        # wrap note
        words, line, y = notes.split(), "", 52
        for w_ in words:
            if d.textlength(line + w_ + " ", font=font) > W - 28:
                d.text((14, y), line, font=font, fill=(190, 190, 200)); y += 26; line = ""
            line += w_ + " "
        if line: d.text((14, y), line, font=font, fill=(190, 190, 200))
        for i, v in enumerate(members):
            cx = 10 + (i % cols) * (cell_w + 10)
            cy = head_h + (i // cols) * (cell_h_img + label_h + 10)
            for j, view in enumerate(("front", "back")):
                im = Image.open(OUT / f"{v['id']}_{view}.png").resize((iw, cell_h_img))
                canvas.paste(im, (cx + j * (iw + 8), cy))
            # wrap label to cell width, max 2 lines
            words, lines, line = v["label"].split(), [], ""
            for w_ in words:
                if d.textlength(line + w_ + " ", font=font_b) > cell_w and line:
                    lines.append(line); line = ""
                line += w_ + " "
            lines.append(line)
            for k, ln in enumerate(lines[:2]):
                d.text((cx, cy + cell_h_img + 4 + k * 28), ln.strip(),
                       font=font_b, fill=(255, 220, 130) if i == 0 else (255, 255, 255))
        out = OUT / f"{sheet}.png"; canvas.save(out)
        print("sheet", out, canvas.size)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", default="")
    ap.add_argument("--sheets-only", action="store_true")
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True); WORK.mkdir(parents=True, exist_ok=True)
    variants, lucia_cur = build_variants()
    print(f"{len(variants)} variants; lucia current sliders {lucia_cur}")
    print("unnamed other (list only, no pose asset):", OTHER3)
    if not args.sheets_only:
        if args.only:
            chars = {}
            for v in variants:
                if args.only not in v["id"]: continue
                if v["who"] not in chars: chars[v["who"]] = Char(v["who"])
                chars[v["who"]].render(v, v["sliders"], v["views"],
                                       gc_slider=v.get("gc"), force=args.force)
        else:
            for who in ("lucia", "jason"):
                Char(who).render_batch([v for v in variants if v["who"] == who])
    if not args.only and not os.environ.get("SG_CHUNKS"):
        make_sheets(variants, lucia_cur)
        manifest = dict(
            lucia_current_sliders=lucia_cur,
            unnamed_other_list_only=OTHER3,
            shape_label_presets={n: dict(muscle=m, weight=w) for n, m, w in SHAPE_LABELS},
            variants=[{k: v.get(k) for k in ("id", "who", "label", "sheet", "views", "sliders", "world_girths")} for v in variants])
        json.dump(manifest, open(OUT / "manifest.json", "w"), indent=1)
        print("manifest", OUT / "manifest.json")

if __name__ == "__main__":
    main()
