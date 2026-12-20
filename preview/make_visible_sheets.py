#!/usr/bin/env python3
"""Sheets/crops/measurements for visible-fix renders."""
import json, pathlib
from PIL import Image, ImageDraw, ImageFont
HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "options-2026-12-20/visible-fix"
def font(n):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        try: return ImageFont.truetype(p, n)
        except Exception: pass
    return ImageFont.load_default()
def labeled(path, label, w=640):
    im = Image.open(path).convert("RGB"); im = im.crop((int(im.width*.13),int(im.height*.04),int(im.width*.87),int(im.height*.97))); im = im.resize((w, int(im.height*w/im.width)))
    bar = Image.new("RGB", (w, 44), (15,15,20)); d = ImageDraw.Draw(bar)
    d.text((10, 8), label, fill=(255,255,120), font=font(24))
    out = Image.new("RGB", (w, im.height+44)); out.paste(bar,(0,0)); out.paste(im,(0,44))
    return out
def sheet(items, dst, cols=2):
    cells = [labeled(p, l) for p, l in items]
    rows = (len(cells)+cols-1)//cols
    W = cols*cells[0].width; H = rows*cells[0].height
    s = Image.new("RGB", (W,H), (30,30,30))
    for i,c in enumerate(cells): s.paste(c, ((i%cols)*c.width, (i//cols)*c.height))
    s.save(dst); print(dst, s.size)
# before/after
for mode in ("base","outfit"):
    for view in ("front","back","side"):
        sheet([(OUT/f"before_v26max_{mode}_{view}.png", f"BEFORE V26 all-max {mode} {view}"),
               (OUT/f"after_v29_{mode}_{view}.png", f"AFTER V29 hip.21 butt.23 thigh.31 {mode} {view}")],
              OUT/f"sheet_before_after_{mode}_{view}.png")
# zoom crops front base: head/neck, bust/torso/arms, hips/thighs (fractions of height)
for name, (y0,y1) in {"head_neck":(0.15,0.34),"bust_torso_arms":(0.28,0.50),"hips_thighs":(0.42,0.68)}.items():
    cells=[]
    for tag,label in (("before_v26max_base","BEFORE all-max"),("after_v29_base","AFTER .21/.23/.31")):
        im=Image.open(OUT/f"{tag}_front.png").convert("RGB")
        crop=im.crop((0,int(im.height*y0),im.width,int(im.height*y1)))
        crop=crop.resize((900,int(crop.height*900/crop.width)))
        bar=Image.new("RGB",(900,44),(15,15,20)); ImageDraw.Draw(bar).text((10,8),f"{label} {name}",fill=(255,255,120),font=font(26))
        o=Image.new("RGB",(900,crop.height+44)); o.paste(bar,(0,0)); o.paste(crop,(0,44)); cells.append(o)
    s=Image.new("RGB",(1800,cells[0].height)); s.paste(cells[0],(0,0)); s.paste(cells[1],(900,0))
    s.save(OUT/f"crop_{name}.png"); print("crop",name,s.size)
# silhouette overlay front base: before red outline, after cyan
import numpy as np
def mask(p):
    a=np.asarray(Image.open(p).convert("RGB")).astype(int)
    bg=np.median(np.concatenate([a[:20].reshape(-1,3),a[-20:].reshape(-1,3)]),axis=0)
    return np.abs(a-bg).sum(2) > 60
b=mask(OUT/"before_v26max_base_front.png"); a=mask(OUT/"after_v29_base_front.png")
ov=np.zeros((*b.shape,3),np.uint8)+25
ov[b&~a]=[255,60,60]; ov[a&~b]=[60,220,255]; ov[a&b]=[150,150,150]
im=Image.fromarray(ov).resize((900,900))
bar=Image.new("RGB",(900,64),(15,15,20)); d=ImageDraw.Draw(bar)
d.text((10,6),"SILHOUETTE front base: grey=both  red=BEFORE only  cyan=AFTER only",fill=(255,255,120),font=font(22))
o=Image.new("RGB",(900,964)); o.paste(bar,(0,0)); o.paste(im,(0,64)); o.save(OUT/"silhouette_overlay.png")
# width measurements per band (px of 640)
meas={}
for tag in ("before_v26max_base","after_v29_base"):
    m=mask(OUT/f"{tag}_front.png"); h=m.shape[0]
    meas[tag]={band:int(m[int(h*y0):int(h*y1)].any(0).sum()) if False else int(max((np.where(r)[0].max()-np.where(r)[0].min()+1) if r.any() else 0 for r in m[int(h*y0):int(h*y1)]))
               for band,(y0,y1) in {"head":(0.02,0.16),"shoulders_arms":(0.20,0.34),"bust":(0.28,0.40),"waist":(0.40,0.50),"hips":(0.48,0.60),"thighs":(0.58,0.72)}.items()}
json.dump(meas, open(OUT/"width_measurements.json","w"), indent=1); print(meas)
# min/max pair sheets, 4 sliders per sheet (8 cells, 2 cols)
import render_body_options as R
sliders=R.SHAPE6+R.MUSCLE14+R.WEIGHT12
for i in range(0,len(sliders),4):
    items=[]
    for k in sliders[i:i+4]:
        for tag in ("min","max"):
            items.append((OUT/f"pair_{R.slug(k)}_{tag}_front.png", f"{k} {tag.upper()}"))
    sheet(items, OUT/f"sheet_pairs_{i//4+1:02d}.png")
print("sheets done")
