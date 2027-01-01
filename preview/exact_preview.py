#!/usr/bin/env python3
"""Exact-as-possible preview from a GIVEN save file, fresh every run.
Muse Fringe 2027-01-01. Fixes stale-profile bug: worn outfit/hair/sliders/
levels/tattoos are read from the save passed in, never current-save/profile.json
(2026-12-18). Pieces with no Save Garage assets3d model are named, not faked.
Body = cross-section-only bone girth (Y/Z, length axis X held) from sliders (Save Garage bodyPose maths);
game blendshapes + level-look art are NOT in assets, so body is approximate.
Tattoo overlay textures are not in assets3d: listed, not drawn.
Usage: exact_preview.py <save_data> <label> <outdir> [save2 label2]
"""
import json, math, os, pathlib, struct, subprocess, sys, textwrap
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent
sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE/"pylibs"))
import numpy as np
import current_save_preview as C
import render_all_hairstyles as R
from audit_exact_preview import read as audit_read
from PIL import Image, ImageDraw, ImageFont

def uncapped(regions):
    clamp=lambda v,lo,hi:max(lo,min(hi,v)); w=lambda n:clamp(regions.get(n,0) or 0,-1,1)
    m=lambda n:clamp(regions.get(n,0) or 0,0,1); p=lambda n:clamp(regions.get(n,0) or 0,0,1)
    F=lambda x:clamp(x,0.80,1.34)  # Save Garage official bodyPose cap: clean, less clothing glitch
    world=dict(
      hip=F(1+.16*w('Weight: hip')+.10*m('Muscle: hip')+.13*p('Butt: shape')+.13*w('Weight: butt')+.09*m('Muscle: butt')),
      lowBelly=F(1+.18*w('Weight: belly')+.10*w('Weight: obliques')+.03*m('Muscle: belly')+.03*m('Muscle: obliques')),
      waist=F(1+.12*w('Weight: belly')+.13*w('Weight: obliques')+.02*m('Muscle: belly')+.04*m('Muscle: obliques')),
      chest=F(1+.20*w('Chest: volume')+.13*w('Weight: chest')+.10*w('Weight: back')+.15*m('Muscle: chest')+.11*m('Muscle: back')),
      neck=F(1+.15*w('Weight: neck')+.13*m('Muscle: neck')),
      shoulder=F(1+.16*w('Weight: shoulder')+.16*m('Muscle: shoulder')),
      upperArm=F(1+.16*w('Weight: upper arm')+.18*max(m('Muscle: upper arm'),m('Muscle: biceps'),m('Muscle: triceps'))),
      forearm=F(1+.15*w('Weight: forearm')+.15*m('Muscle: forearm')),
      thigh=F(1+.16*w('Weight: thigh')+.15*m('Muscle: thigh')+.13*p('Thigh: upper width')+.05*p('Butt: shape')+.05*w('Weight: butt')),
      calf=F(1+.15*w('Weight: calf')+.14*m('Muscle: calf')))
    # girth smoothing: blendshapes distribute; sharp hip->waist->chest jumps
    # pinched waist and split garments. Smooth chains toward neighbours.
    for chain in (["hip","lowBelly","waist","chest","neck"],["chest","shoulder","upperArm","forearm"],["hip","thigh","calf"]):
        vals=[world[k] for k in chain]
        for i,k in enumerate(chain):
            lo=vals[i-1] if i else vals[i]; hi=vals[i+1] if i+1<len(vals) else vals[i]
            world[k]=0.5*vals[i]+0.25*lo+0.25*hi
    # clean gate: girth neighbour ratio cap 1.12, no pinch/split
    for chain in (["hip","lowBelly","waist","chest","neck"],["chest","shoulder","upperArm","forearm"],["hip","thigh","calf"]):
        for _ in range(8):
            for a,b in zip(chain,chain[1:]):
                hi,lo=max(world[a],world[b]),min(world[a],world[b])
                if hi/lo>1.12:
                    mid=(hi+lo)/2
                    for k in (a,b): world[k]=min(max(world[k],mid/1.12**0.5),mid*1.12**0.5)
    bones={}
    def setb(n,world_,parent):
        local=world_/parent
        if abs(local-1)>=1e-3: bones[n]={"s":[1,local,local]}  # girth only: bone local X = length axis, uniform scale crushed/stretched height+limbs
    setb('SKEL_Pelvis',world['hip'],1); setb('SKEL_Spine_Root',world['lowBelly'],world['hip'])
    setb('SKEL_Spine1',world['waist'],world['lowBelly']); setb('SKEL_Spine2',world['chest'],world['waist'])
    setb('SKEL_Neck0',world['neck'],world['chest']); setb('SKEL_Head',1,world['neck'])
    for s in 'LR':
        setb(f'SKEL_{s}_Clavicle',world['shoulder'],world['chest'])
        setb(f'SKEL_{s}_UpperArm',world['upperArm'],world['shoulder'])
        setb(f'SKEL_{s}_Forearm',world['forearm'],world['upperArm'])
        setb(f'SKEL_{s}_Hand',1,world['forearm'])
        setb(f'SKEL_{s}_Thigh',world['thigh'],world['hip'])
        setb(f'SKEL_{s}_Calf',world['calf'],world['thigh'])
        setb(f'SKEL_{s}_Foot',1,world['calf'])
    return bones,world
R.body_pose=lambda s: uncapped(s)[0]

# slot_npz defs (hair strand -> ribbons npz), same route as render_v34
src=(HERE/"options-2026-12-20/npc-hair-all/render_jason_npc.py").read_text()
head=src.split("# ---------- render batches")[0]; ns={}
exec("import os,pathlib,sys\nsys.path.insert(0,%r);sys.path.insert(0,%r)\nimport numpy as np\nimport render_all_hairstyles as R\nimport current_save_preview as C\n"%(str(HERE),str(HERE/"pylibs")),ns)
exec(head[head.index("def slot_npz"):],ns); slot_npz=ns["slot_npz"]

def build_spec(who, prof, out):
    ch=prof["chars"][who]; spec_dir=out/"spec"; spec_dir.mkdir(parents=True,exist_ok=True)
    entries=[("base",None,"hdp")]; missing=[]
    for iid in ch["worn"]:
        gs=[g for g in C.BY.get(iid,[]) if g["character"]==who] or C.BY.get(iid,[])
        if gs: entries.append((iid,gs[0],"hdp"))
        elif iid=="a1f3e038":
            # Police shirt has no assets3d model; Police vest 24fa27f3 (same Police
            # outfit) as LABELLED stand-in so preview is not topless/glitched.
            gs=[g for g in C.BY.get("24fa27f3",[]) if g["character"]==who]
            if gs: entries.append(("24fa27f3",gs[0],"hdp"))
            missing.append((iid,"Police shirt (stand-in shown: Police vest 24fa27f3)"))
        else: missing.append((iid,ch["worn_names"].get(iid)))
    for key in ("style","beard","brows","lashes"):
        v=ch["hair"].get(key)
        if not v: continue
        gs=[g for g in C.BY.get(v["id"],[]) if g["character"]==who] or C.BY.get(v["id"],[])
        if gs: entries.append((v["id"],gs[0],"web"))
        else: missing.append((v["id"],f"{key}: {v['name']}"))
    def masks_for(layer,own):
        o=[]
        for label,g,_ in entries:
            if g is None or label==own: continue
            for lay,mask in (g.get("hides") or []):
                if lay==layer: o.append(mask)
        return o
    files=[]; base_layers=C.MANIFEST["characters"][who]["base"]["mesh_layers"]
    for label,g,tr in entries:
        if g is None:
            srcp=C.decode(C.fetch(C.tier(C.MANIFEST["characters"][who]["base"],tr)))
            gg,buf=C.load_glb(srcp); parts=C.MANIFEST["characters"][who]["base"]["parts"]
            for mi,part in enumerate(parts):
                if mi>=len(gg["meshes"]): break
                layer=base_layers.get(part); masks=masks_for(layer,"base")
                if masks:  # clean gate: cull BASE skin only under opaque garments (game masks), never garments; kills waist triangle
                    C.cull({"meshes":[gg["meshes"][mi]],"accessors":gg["accessors"],"bufferViews":gg["bufferViews"]},buf,layer,masks)
            dst=spec_dir/f"{who}_base_prepped.glb"; C.save_glb(gg,buf,dst)
            files.append({"label":"base","path":str(dst),"tint":None}); continue
        srcp=C.decode(C.fetch(C.tier(g,tr)))
        if g.get("strand_hair"):
            dst=spec_dir/f"{who}_{label}_hair.glb"
            C.hair_ribbons(srcp,dst,0.0007 if g["slot"] in ("brows","lashes") else 0.0016)
            files.append({"label":label,"path":str(dst),"tint":None}); continue
        gg,buf=C.load_glb(srcp)  # no hide-cull (waist holes)
        dst=spec_dir/f"{who}_{label}_prepped.glb"; C.save_glb(gg,buf,dst)
        tint=g.get("preset_rgb") if g.get("colours_baked") is not True else None
        files.append({"label":label,"path":str(dst),"tint":tint})
    spec={"char":who,"files":files}
    sp=spec_dir/f"{who}_spec.json"; json.dump(spec,open(sp,"w"),indent=1)
    return sp,missing

def build_exe(out):
    c=R.RASTER_C.replace("cam[0]=0.16f; cam[1]=-1.14f; cam[2]=top-0.22f;","cam[0]=0.30f; cam[1]=-2.85f; cam[2]=top-0.82f;")
    c=c.replace("look[0]=0; look[1]=0; look[2]=top-0.30f;","look[0]=0; look[1]=0; look[2]=top-0.86f;")
    srcp=out/"_raster_full.c"; srcp.write_text(c); exe=out/"_raster_full"
    subprocess.run(["cc","-O3","-o",str(exe),str(srcp),"-lm"],check=True,capture_output=True)
    return exe

def render(who,body,npzs,stem,out,exe):
    R.OUT=out; scene=R.scene_prep(who,body); data=open(scene,"rb").read()
    ntex,=struct.unpack_from("<i",data,0); p=4
    for _ in range(ntex):
        w,h=struct.unpack_from("<ii",data,p); p+=8+w*h*4
    ntri,=struct.unpack_from("<i",data,p); hdr_end=p; p+=4
    tris=np.frombuffer(data,dtype=np.float32,count=ntri*3*11,offset=p).reshape(-1,11).copy()
    tri_tex=data[p+ntri*3*11*4:p+ntri*3*11*4+ntri*2*4]
    poss,cols,idxs,base=[],[],[],0
    for npz in npzs:
        z=np.load(npz); poss.append(z["pos"]); cols.append(z["col"])
        idxs.append(z["idx"].astype(np.int64)+base); base+=len(z["pos"])
    pos=np.concatenate(poss); col=np.concatenate(cols); idx=np.concatenate(idxs)
    for view,deg in (("front",0),("back",180),("side",90)):
        a=math.radians(deg); ca,sa=math.cos(a),math.sin(a)
        def rot(v):
            v=v.copy(); x,y=v[:,0].copy(),v[:,1].copy()
            v[:,0]=ca*x-sa*y; v[:,1]=sa*x+ca*y; return v
        t2=tris.copy(); t2[:,:3]=rot(t2[:,:3]); t2[:,3:6]=rot(t2[:,3:6])
        sc=out/f"_scene_{stem}_{view}.bin"
        with open(sc,"wb") as f:
            f.write(data[:hdr_end]); f.write(struct.pack("<i",ntri))
            f.write(t2.astype(np.float32).tobytes()); f.write(tri_tex)
        hp=rot(pos.astype(np.float64)).astype(np.float32)
        verts=np.zeros((len(hp),11),np.float32); verts[:,:3]=hp; verts[:,8:11]=col
        hb=str(out/f"_{stem}_{view}.bin")
        with open(hb,"wb") as f:
            f.write(struct.pack("<ii",len(hp),len(idx))); f.write(verts.tobytes()); f.write(idx.astype(np.int32).tobytes())
        png=out/f"{stem}_full_{view}.png"; ppm=str(png)+".ppm"
        lst=out/"_list.txt"; lst.write_text(f"{hb} {ppm}")
        r=subprocess.run([str(exe),str(sc),str(body["head_top"]),str(lst)],capture_output=True,text=True)
        assert r.returncode==0 and os.path.exists(ppm),(stem,view,r.stderr[-300:])
        Image.open(ppm).resize((540,675),Image.LANCZOS).save(png)
        os.unlink(ppm); os.unlink(sc); os.unlink(hb); print("rendered",png.name)

def run(save,label,out,exe):
    prof=audit_read(save); prof["label"]=label
    # sliders: drop None (unset=default)
    for who in ("lucia","jason"):
        prof["chars"][who]["sliders"]={k:v for k,v in prof["chars"][who]["sliders"].items() if v is not None}
    json.dump(prof,open(out/f"profile_{label}.json","w"),indent=1)
    lane,_=R.lane_a_colours(); results={}
    for who in ("lucia","jason"):
        ch=prof["chars"][who]; sp,missing=build_spec(who,prof,out)
        print(label,who,"worn",ch["worn_names"],"missing",missing)
        body=R.bake_body(who,spec_path=sp,profile=prof,out_dir=out/f"bake_{label}")
        # garment fit inflation: game refits cloth to blendshape; rigid skinning
        # leaves waist holes/skin poke at extreme girth. Inflate non-base baked
        # pieces 5mm along normals (once, fresh outdir) to close fit gaps.
        for e in body["files"]:
            if e["label"]=="base": continue
            gg,bb=C.load_glb(e["path"])
            for mesh in gg["meshes"]:
                for prim in mesh["primitives"]:
                    at=prim["attributes"]
                    if "NORMAL" not in at: continue
                    pos,_=C.acc(gg,bb,at["POSITION"]); nor,na=C.acc(gg,bb,at["NORMAL"])
                    nor=nor.astype(float)
                    if na.get("normalized") and nor.max()>1.01: nor/=32767.0
                    nor/=np.maximum(np.linalg.norm(nor,axis=1,keepdims=True),1e-9)
                    newp=(pos.astype(float)+nor*0.005).astype(np.float32)
                    R.acc_write_stride(gg,bb,at["POSITION"],newp)
            C.save_glb(gg,bb,e["path"])
        # hair style npz in save colour; beard stand-in if no model
        npzs=[]; hair=ch["hair"]; style=hair["style"]
        gs=[g for g in C.BY.get(style["id"],[]) if g["character"]==who and g["slot"]=="hair"]
        colour=lane.get(hair["colour"]["id"],[60,40,30])
        if gs:
            rel=C.tier(gs[0],"web"); R.fetch_all([rel])
            npz=str(out/f"_npz_{label}_{who}_hair.npz")
            res=slot_npz((rel,"hair",colour,body["delta"],npz)); print(label,who,"hair",res)
            if res.get("ok"): npzs.append(npz)
        if who=="jason" and hair.get("beard"):
            # Light Growth bd527351 has no assets3d model; d1259691 stand-in, labelled
            rel="wardrobe/jason/hair/d1259691_01a341feb84a39ca.glb"; R.fetch_all([rel])
            npz=str(out/f"_npz_{label}_jason_beard.npz")
            res=slot_npz((rel,"beard",lane.get("09002d44",[28,23,20]),body["delta"],npz))
            if not res.get("ok"): res=slot_npz((rel,"hair",lane.get("09002d44",[28,23,20]),body["delta"],npz))
            print(label,"beard stand-in",res)
            if res.get("ok"): npzs.append(npz)
        stem=f"{who}_{label}"
        render(who,body,npzs,stem,out,exe)
        results[who]={"missing":missing,"girths":{k:round(v,3) for k,v in uncapped(ch["sliders"])[1].items()},
                      "worn_names":ch["worn_names"],"hair":hair,"tattoos":len(ch["tattoos_worn"])}
    json.dump(results,open(out/f"results_{label}.json","w"),indent=1)
    return prof,results

def font(n,bold=True):
    return ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",n)
def sheet(title,rows,footer,dst):
    cells=[]
    for row in rows:
        rc=[]
        for path,label in row:
            im=Image.open(path).convert("RGB").resize((540,675))
            lines=textwrap.wrap(label,38)[:4]
            bar=Image.new("RGB",(540,26*len(lines)+12),(15,15,20)); d=ImageDraw.Draw(bar)
            for i,ln in enumerate(lines): d.text((10,6+i*26),ln,fill=(255,255,120),font=font(21))
            o=Image.new("RGB",(540,675+bar.height),(30,30,30)); o.paste(bar,(0,0)); o.paste(im,(0,bar.height)); rc.append(o)
        cells.append(rc)
    W=max(len(r) for r in cells)*540; H=96+sum(max(c.height for c in r) for r in cells)+110
    s=Image.new("RGB",(W,H),(25,25,30)); d=ImageDraw.Draw(s)
    for i,ln in enumerate(textwrap.wrap(title,110)[:3]): d.text((14,10+i*28),ln,fill=(255,255,255),font=font(24))
    y=96
    for r in cells:
        for i,c in enumerate(r): s.paste(c,(i*540,y))
        y+=max(c.height for c in r)
    for i,ln in enumerate(textwrap.wrap(footer,118)[:4]): d.text((14,y+8+i*22),ln,fill=(200,200,200),font=font(18,False))
    s.save(dst); print(dst,s.size)

if __name__=="__main__":
    out=pathlib.Path(sys.argv[3]); out.mkdir(parents=True,exist_ok=True)
    exe=build_exe(out)
    pairs=[(sys.argv[1],sys.argv[2])]
    if len(sys.argv)>5: pairs.append((sys.argv[4],sys.argv[5]))
    done=[run(s,l,out,exe) for s,l in pairs]
    rows=[]
    for (save,label),(prof,res) in zip(pairs,done):
        for who in ("jason","lucia"):
            lv=[x for x in prof["levels"] if x["key"]==who][0]
            lab=f"{who.upper()} {label} muscle{lv['muscle']} weight{lv['weight']} body{lv['body']} hair {res[who]['hair']['style']['name']} worn {len(res[who]['worn_names'])} pieces"
            rows.append([(out/f"{who}_{label}_full_{v}.png",f"{lab} - {v}") for v in ("front","back","side")])
    sheet("EXACT-PREVIEW FIX: outfit/hair read fresh from save (not Dec 18 profile) - current vs V34",
          rows,
          "Missing models named in results json (Lucia Police shirt a1f3e038 no assets3d model; Jason Light Growth beard stand-in). Tattoos listed not drawn (no overlay textures in assets3d). Body bone-scale approximation of game blendshapes; level-look art not in assets. Flat raster light, not game lighting.",
          out/"sheet_exact_preview_current_vs_v34.png")
    print("DONE",out)
