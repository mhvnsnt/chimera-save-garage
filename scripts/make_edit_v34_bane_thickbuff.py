import sys,hashlib,pathlib,json,math
sys.path.insert(0,"preview-route/pylibs"); sys.path.insert(0,"save-garage-src/engine")
import xboxsave,savedit,charlooks,levels,barber,guns,featurelib as fl,money,challenges,items,itemcatalog,garmentnames
keys=xboxsave.parse_keys(open("work-inventory/keys.json","rb").read())
base=pathlib.Path("xbox-save-backup/gta6-xbox-20270101-193842/SARC0014_savedgame/Save_Game_Data")
raw=base.read_bytes(); jsav,h=xboxsave.decode(raw,keys)
print("BASE manual",h.title,len(raw),hashlib.sha256(raw).hexdigest())
def vals(data,who):
 shape=charlooks.read(data)["characters"][who].get("shape",{}); out={}
 for s in charlooks.SLIDERS:
  kit=shape.get(s["id"]); out[s["name"]]=([a for a,k in s["opts"] if k==kit][0] if kit else None)
 return out
def pick(spec):
 p={}
 for s in charlooks.SLIDERS:
  if s["name"] in spec:
   opts=[k for a,k in s["opts"] if a==spec[s["name"]]]
   assert opts,(s["name"],spec[s["name"]],[a for a,k in s["opts"]])
   p[s["id"]]=opts[0]
 return p
JASON={"Butt: shape":0.4,"Chest: height":0.0,"Chest: lift":0.0,"Chest: volume":0.5,"Hip: height":0.0,"Thigh: upper width":0.9,
 **{f"Muscle: {n}":1.0 for n in ["back","belly","biceps","butt","calf","chest","forearm","hip","neck","obliques","shoulder","thigh","triceps","upper arm"]},
 "Weight: back":0.6,"Weight: belly":0.2,"Weight: butt":0.3,"Weight: calf":0.5,"Weight: chest":0.6,"Weight: forearm":0.6,"Weight: hip":0.3,"Weight: neck":0.7,"Weight: obliques":0.4,"Weight: shoulder":0.6,"Weight: thigh":0.5,"Weight: upper arm":0.6}
LUCIA={"Butt: shape":0.1,"Thigh: upper width":0.3,
 "Muscle: back":0.8,"Muscle: belly":0.6,"Muscle: biceps":1.0,"Muscle: butt":0.6,"Muscle: calf":0.8,"Muscle: chest":0.8,"Muscle: forearm":1.0,"Muscle: hip":0.6,"Muscle: neck":0.6,"Muscle: obliques":0.6,"Muscle: shoulder":1.0,"Muscle: thigh":0.8,"Muscle: triceps":1.0,"Muscle: upper arm":1.0,
 "Weight: back":0.5,"Weight: belly":0.2,"Weight: butt":0.2,"Weight: calf":0.3,"Weight: chest":0.5,"Weight: forearm":0.5,"Weight: hip":0.2,"Weight: neck":0.3,"Weight: obliques":0.3,"Weight: shoulder":0.5,"Weight: thigh":0.3,"Weight: upper arm":0.5}
before={"lucia":vals(jsav,"lucia"),"jason":vals(jsav,"jason")}
lv_before=levels.read(jsav)["characters"]; bar_before={c["key"]:c["current"] for c in barber.read(jsav)["characters"]}
by={e['id']:e for e in itemcatalog.ITEMS}
lab={k:v[0] for k,v in garmentnames.LABELS.items() if 'mask' in v[0].lower() and k in by}
def have_of(b):
 _,invs=guns._inventories(fl.Save(b).text(money.SEC_INV))
 return {who:items._State(invs[nth],who).have for who,_,nth in items.CHARACTERS}
have=have_of(jsav); missing={}
for who,code in [('lucia','L'),('jason','J')]:
 mine=[k for k in lab if code in by[k]['c']]
 missing[who]=[k for k in mine if int(k,16) not in have[who]]
add=[{'owner':who,'item':k} for who in missing for k in missing[who]]
edit={"charLooks":{"experimental":True,"lucia":{"shape":pick(LUCIA)},"jason":{"shape":pick(JASON)}},
 "world":{"levels":{"lucia":{"muscle":4,"weight":0},"jason":{"muscle":3,"weight":2}}},
 "guns":{"lucia":"all","jason":"all","experimental":{"lucia":"all","jason":"all"}},
 "missingAmmo":{"lucia":"all","jason":"all"},
 "completion":{"cheats":{"cheats":"all","story_flag":False}}}
if add: edit["items"]={"add":add}
out,log=savedit.apply(jsav,edit)
TARGETS=dict(savedit.AMMO_FULL); TARGETS.update({"launched_grenade":12,"launched_rpg":5,"speargun":10,"special_flare":6,"special_stun":12,"thrown_grenade":5,"thrown_bomb":4,"molotov":5,"thrown_flashbang":5})
sec=fl.Save(out).text(money.SEC_INV)
changes=[{"inv":a["inv"],"idx":a["idx"],"value":a["value"],"newValue":TARGETS[a["type"]]} for a in savedit.ammo(sec) if a["type"] in TARGETS and a["value"]<TARGETS[a["type"]]]
if changes: out,log2=savedit.apply(out,{"ammo":changes}); log+=log2
after={"lucia":vals(out,"lucia"),"jason":vals(out,"jason")}
for who,spec in [("lucia",LUCIA),("jason",JASON)]:
 for n,v in spec.items(): assert after[who][n]==v,(who,n,after[who][n],v)
lv=levels.read(out)["characters"]
assert lv[0]["levels"]["muscle"]["value"]==4 and lv[0]["weight"]["value"]==0 and lv[0]["body"]["value"]==16,lv[0]
assert lv[1]["levels"]["muscle"]["value"]==3 and lv[1]["weight"]["value"]==2,lv[1]
bar_after={c["key"]:c["current"] for c in barber.read(out)["characters"]}
assert bar_after==bar_before,(bar_before,bar_after)
assert challenges.read_cheats(out)["unlocked"]==62
have2=have_of(out); mask_after={}
for who,code in [('lucia','L'),('jason','J')]:
 mine=[k for k in lab if code in by[k]['c']]; miss=[k for k in mine if int(k,16) not in have2[who]]
 mask_after[who]=(len(mine)-len(miss),len(mine),miss)
enc=xboxsave.encode(out,raw,keys); hdr=xboxsave.save_game_header(enc)
d=pathlib.Path("edit-package-v34-bane-thickbuff-2027-01-01"); d.mkdir(exist_ok=True)
(d/"Save_Game_Data").write_bytes(enc); (d/"Save_Game_Header").write_bytes(hdr)
js2,h2=xboxsave.decode(enc,keys); ok=js2==out
b64len=4*math.ceil(len(enc)/3); chunks=math.ceil(b64len/42000)
audit={"before":before,"after":after,"jason_spec":JASON,"lucia_spec":LUCIA,
 "levels_before":[{"key":c["key"],"muscle":c["levels"]["muscle"]["value"],"weight":c["weight"]["value"],"body":c["body"]["value"]} for c in lv_before],
 "levels_after":[{"key":c["key"],"muscle":c["levels"]["muscle"]["value"],"weight":c["weight"]["value"],"body":c["body"]["value"],"look":c["body"]["look"]} for c in lv],
 "hair_preserved":bar_after,"masks_missing_before":missing,"masks_after":mask_after}
(d/"audit_v34.json").write_text(json.dumps(audit,indent=1))
report=f"""# V34 Jason comic Bane + Lucia thick fat-buff (PREVIEW, NO UPLOAD) — Muse Fringe
Base newest manual SARC0014 clientFileTime 2027-01-01T15:59:04Z EXPECTED_ETAG=0x8DF68204AB8909B data {len(raw)} B SHA-256 {hashlib.sha256(raw).hexdigest()}; autosave older 15:55:17Z. Fresh re-download 19:38Z byte-identical, etag unchanged. Sealed backup xbox-save-backup/SEALED-V34-PREP-20270101-1332CST/. Upload only user verdict + game fully closed; rebase if progress changes.
- Data {len(enc)} B SHA-256 {hashlib.sha256(enc).hexdigest()}
- Header {len(hdr)} B SHA-256 {hashlib.sha256(hdr).hexdigest()}
- Base64 {b64len} split 42000 = {chunks} chunks SAVE_DATA_00..{chunks-1:02d}; clear stale trailing.
Decode-back "{h2.title}" JSAV identical {ok} checksum {h2.checksum_ok} header {xboxsave.check_save_game_header(hdr,enc)}

## Audit current -> V34
Current hair preserved exactly (changed in play since V33): {json.dumps(bar_after)}
Levels before {json.dumps(audit['levels_before'])} -> after {json.dumps(audit['levels_after'])}
Jason Bane: muscle level 3/3 in-game max (Jason cannot 5/5), weight level 2 moderate-high body {lv[1]['body']['value']}, all 14 muscle sliders 1.0, weight back/chest/forearm/shoulder/upper-arm 0.6, neck weight 0.7, calf/thigh weight 0.5, butt/hip weight 0.3, belly weight 0.2 low (depth, not obese/pregnant), butt shape 0.4 (preview pelvis flare fix), thigh width 0.9, chest volume 0.5.
Lucia thick fat-buff not OP: muscle 4 = 5/5 Max Enhanced (was dropped to 2), weight level forced 0/body16 Bodybuilder (top strength cannot hold fat level; fat thickness via sliders), buffest arms biceps/triceps/forearm/upper-arm/shoulder 1.0, chest/back/thigh/calf muscle 0.8, neck muscle 0.6/weight 0.3 matched moderate, weight chest/back/shoulder/upper-arm/forearm 0.5, belly 0.2, hip/butt/thigh weight 0.2/0.2/0.3 written (.21/.23/.31 exact, NOT maxed, no super-fat-lady lower), butt shape 0.1, thigh width 0.3.
Kept/topped: outfits/progress/hair/beard preserved, guns all both, ammo full (true infinite cannot store active), cheats 62/62, masks missing {missing} -> {mask_after}.
Full slider audit audit_v34.json. Script work-inventory/make_edit_v34_bane_thickbuff.py
"""
(d/"EDIT_REPORT_V34.md").write_text(report); print(report)
assert ok
