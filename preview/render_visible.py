#!/usr/bin/env python3
"""Visible-difference preview fix 2026-12-20.
Why old sheets looked same: (1) outfit hid body, (2) bodyPose girth cap 1.34
ate max-build width, (3) chest height/lift + hip height ignored by bodyPose,
(4) muscle/fat LEVELS have no preview asset, (5) hair recoloured Intense
Dark Brown from stale Dec18 colour row; user in-game = Pastel Lilac.
Fix: uncapped girth (0.60-1.85), Pastel Lilac fc93c855 #b49bd6, no visor,
base/nudist + outfit, V26max vs V29 before/after, min-vs-max pairs per
slider large, gc delta poses for chest height/lift/hip height at -1/+1.
Still approximate: levels/tattoos absent, head held, hair unskinned."""
import json, os, pathlib, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault("LD_LIBRARY_PATH", os.path.expanduser("~/workspace/tools/egl/usr/lib/x86_64-linux-gnu"))
os.environ.setdefault("__EGL_VENDOR_LIBRARY_DIRS", os.path.expanduser("~/workspace/tools/egl/usr/share/glvnd/egl_vendor.d"))
os.environ.setdefault("LIBGL_ALWAYS_SOFTWARE", "1"); os.environ.setdefault("EGL_PLATFORM", "surfaceless")
import numpy as np
import current_save_preview as C
import render_body_options as R

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "options-2026-12-20/visible-fix"
OUT.mkdir(parents=True, exist_ok=True)
R.OUT = OUT; R.WORK = OUT / "_work"; R.WORK.mkdir(exist_ok=True)

def body_pose_uncapped(regions):
    clamp = lambda v, lo, hi: max(lo, min(hi, v))
    w = lambda n: clamp(regions.get(n, 0), -1, 1)
    m = lambda n: clamp(regions.get(n, 0), 0, 1)
    p = lambda n: clamp(regions.get(n, 0), 0, 1)
    F = lambda x: clamp(x, 0.60, 1.85)  # was 0.80-1.34: cap ate the change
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
R.body_pose = body_pose_uncapped

LILAC = "fc93c855"  # Pastel Lilac #b49bd6, user in-game colour
VISOR = "73c480d1"
BASE_ONLY = {"base", "cdb118a2", "2e50b2e8", "5305781b"}

class Char2(R.Char):
    def __init__(self, mode):
        self.who = "lucia"; self.mode = mode
        spec = json.load(open(HERE / "current-save/lucia_spec.json"))
        self.assets = []
        for entry in spec["files"]:
            if entry["label"] == VISOR: continue
            if mode == "base" and entry["label"] not in BASE_ONLY: continue
            if mode == "base" and entry["label"] == "base":
                # prepped base is hide-region culled for outfit; use raw unculled
                entry = dict(entry, path=str(C.decode(C.fetch(C.tier(C.MANIFEST["characters"]["lucia"]["base"], "hdp")))))
            shared = None
            if entry["path"].endswith("_hair.glb"):
                dst = R.WORK / f"lucia_{entry['label']}_lilac.glb"
                if not dst.exists():
                    R.recolour_hair(entry["path"], dst, LILAC,
                                    widen=3.0 if entry["label"] == "cdb118a2" else 1.0)
                    # deepen: pastel swatch washes white under preview lights
                    g, buf = C.load_glb(dst); buf = bytearray(buf)
                    for mesh in g.get("meshes", []):
                        for prim in mesh["primitives"]:
                            at = prim["attributes"]
                            if "COLOR_0" not in at: continue
                            col, _ = C.acc(g, buf, at["COLOR_0"]); col = col.astype(np.float64)
                            col[:, :3] = np.clip(col[:, :3] * np.array([0.50, 0.38, 0.72]), 0, 1)
                            C.acc_write(g, buf, at["COLOR_0"], col.astype(np.float32))
                    C.save_glb(g, buf, dst)
                shared = dst
            self.assets.append(R.Asset(entry, shared))
        base = [a for a in self.assets if a.label == "base"][0]
        self.rest = R.rest_trs(base.g)
    def pose_for(self, sliders, gc_slider=None):
        # gc amount = slider value itself (-1..+1), not just max
        pose, world = super().pose_for(sliders, None)
        if gc_slider:
            amt = float(sliders.get(gc_slider, 0))
            poses = C.MANIFEST["characters"]["lucia"]["poses"]
            pj = json.load(open(C.fetch(poses[R.GC_DELTA[gc_slider]]["file"])))["bones"]
            for name, x in pj.items():
                rest = self.rest.get(name)
                if rest is None: continue
                cur = pose.get(name, rest)
                t = (np.array(rest["t"]) + amt*(np.array(x["t"]) - np.array(rest["t"]))).tolist()
                rq = np.array(rest["r"]); xq = np.array(x["r"])
                if np.dot(rq, xq) < 0: xq = -xq
                # slerp rest->x by amt (amt negative extrapolates opposite)
                dot = np.clip(np.dot(rq, xq), -1, 1); th = np.arccos(dot)
                if th < 1e-6: q = rq
                else: q = (np.sin((1-amt)*th)*rq + np.sin(amt*th)*xq)/np.sin(th)
                s = cur["s"] if name in pose else (np.array(rest["s"]) + amt*(np.array(x["s"])-np.array(rest["s"]))).tolist()
                pose[name] = {"t": t, "r": (q/np.linalg.norm(q)).tolist(), "s": s}
        return pose, world

# bigger Blender chunks (16 vs 6): import dominates under load
import inspect as _ins, textwrap as _tw
_src = _tw.dedent(_ins.getsource(R.Char.render_batch))
_src = _src.replace("range(0, len(variants), 6)", "range(0, len(variants), 16)").replace("ci + 6", "ci + 16")
_ns = dict(R.__dict__); exec(_src, _ns); R.Char.render_batch = _ns["render_batch"]

def default_sliders():
    s = {k: 0.0 for k in R.SHAPE6 + R.MUSCLE14 + R.WEIGHT12}
    s["Butt: shape"] = 0.1
    return s

V26 = json.load(open(HERE.parent / "edit-package-v26-rebased-lucia-2026-12-20/slider_table.json"))["new_sliders"]
V29 = default_sliders(); V29.update({"Weight: hip": 0.21, "Weight: butt": 0.23, "Weight: thigh": 0.31})

RANGES = {}
for k in R.SHAPE6: RANGES[k] = (0.1, 1.0) if k == "Butt: shape" else (0.0, 1.0) if k == "Thigh: upper width" else (-1.0, 1.0)
for k in R.MUSCLE14: RANGES[k] = (0.0, 1.0)
for k in R.WEIGHT12: RANGES[k] = (-1.0, 1.0)

def main():
    meta = {}
    # before/after, base + outfit, front/back/side
    for mode in ("base", "outfit"):
        ch = Char2(mode)
        variants = [
            dict(id=f"before_v26max_{mode}", sliders=V26, views=["front", "back", "side"]),
            dict(id=f"after_v29_{mode}", sliders=V29, views=["front", "back", "side"]),
        ]
        (R.WORK/"arrays_lucia_all.npz").unlink(missing_ok=True); ch.render_batch(variants)
        for v in variants: meta[v["id"]] = v.get("world_girths")
    # min/max pairs, base only, front (+side for shape6)
    ch = Char2("base")
    variants = []
    for k, (lo, hi) in RANGES.items():
        for tag, val in (("min", lo), ("max", hi)):
            s = default_sliders(); s[k] = val
            variants.append(dict(id=f"pair_{R.slug(k)}_{tag}", sliders=s,
                                 views=["front", "side"] if k in R.SHAPE6 else ["front"],
                                 gc=k if k in R.GC_DELTA else None))
    (R.WORK/"arrays_lucia_all.npz").unlink(missing_ok=True); ch.render_batch(variants)
    for v in variants: meta[v["id"]] = v.get("world_girths")
    json.dump({"girths_uncapped": meta, "v26": V26, "v29": V29,
               "hair": "Pastel Lilac fc93c855 #b49bd6 (approx RGB, game carries no RGB)"},
              open(OUT / "meta.json", "w"), indent=1)
    print("DONE", OUT)

if __name__ == "__main__":
    main()
