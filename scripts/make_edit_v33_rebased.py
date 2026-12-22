import sys,hashlib,pathlib,json,math
sys.path.insert(0,"preview-route/pylibs"); sys.path.insert(0,"save-garage-src/engine")
import xboxsave,savedit,charlooks,levels,barber,guns,featurelib as fl,money,challenges,items,itemcatalog,garmentnames
keys=xboxsave.parse_keys(open("work-inventory/keys.json","rb").read())
base=pathlib.Path("xbox-save-backup/gta6-xbox-20261222-080239/SARC0015_savedgame/Save_Game_Data")
raw=base.read_bytes(); jsav,h=xboxsave.decode(raw,keys)
print("BASE autosave",h.title,len(raw),hashlib.sha256(raw).hexdigest())
def vals(data):
 shape=charlooks.read(data)["characters"]["lucia"]["shape"]; out={}
 for s in charlooks.SLIDERS:
  kit=shape.get(s["id"]); out[s["name"]]=([a for a,k in s["opts"] if k==kit][0] if kit else None)
 return out
by={e['id']:e for e in itemcatalog.ITEMS}
lab={k:v[0] for k,v in garmentnames.LABELS.items() if 'mask' in v[0].lower() and k in by}
def have_of(b):
 _,invs=guns._inventories(fl.Save(b).text(money.SEC_INV))
 return {who:items._State(invs[nth],who).have for who,_,nth in items.CHARACTERS}
have=have_of(jsav); missing={}
for who,code in [('lucia','L'),('jason','J')]:
 mine=[k for k in lab if code in by[k]['c']]
 missing[who]=[k for k in mine if int(k,16) not in have[who]]
# 1 NPC-swap hair-only + custom haircolour restore
choice={'experimental':True,
 'lucia':{'preset':'s_f_x_rr_salonbelle_00','parts':['hair'],'custom':[{'part':'haircolour','hash':'fc93c855'}]},
 'jason':{'preset':'g_m_m_san4san_00_hair8','parts':['hair'],'custom':[{'part':'haircolour','hash':'09002d44'}]}}
out,blog=charlooks.apply(jsav,choice)
print("NPC LOG",json.dumps(blog))
# 2 V32 keep: arms, levels 5/5, guns/ammo/cheats/masks
targets=["Muscle: biceps","Muscle: triceps","Muscle: forearm","Muscle: upper arm","Muscle: shoulder","Muscle: neck"]
pick={}
for s in charlooks.SLIDERS:
 if s["name"] in targets: pick[s["id"]]=[k for a,k in s["opts"] if a==1.0][0]
for s in charlooks.SLIDERS:
 if s["name"] in ("Weight: hip","Weight: butt"): pick[s["id"]]=[k for a,k in s["opts"] if a==0.2][0]
 if s["name"]=="Weight: thigh": pick[s["id"]]=[k for a,k in s["opts"] if a==0.3][0]
add=[{'owner':who,'item':k} for who in missing for k in missing[who]]
edit={"charLooks":{"experimental":True,"lucia":{"shape":pick}},
 "world":{"levels":{"lucia":{"muscle":4,"weight":0}}},
 "guns":{"lucia":"all","jason":"all","experimental":{"lucia":"all","jason":"all"}},
 "missingAmmo":{"lucia":"all","jason":"all"},
 "completion":{"cheats":{"cheats":"all","story_flag":False}}}
if add: edit["items"]={"add":add}
out,log=savedit.apply(out,edit)
TARGETS=dict(savedit.AMMO_FULL); TARGETS.update({"launched_grenade":12,"launched_rpg":5,"speargun":10,"special_flare":6,"special_stun":12,"thrown_grenade":5,"thrown_bomb":4,"molotov":5,"thrown_flashbang":5})
sec=fl.Save(out).text(money.SEC_INV)
changes=[{"inv":a["inv"],"idx":a["idx"],"value":a["value"],"newValue":TARGETS[a["type"]]} for a in savedit.ammo(sec) if a["type"] in TARGETS and a["value"]<TARGETS[a["type"]]]
if changes: out,log2=savedit.apply(out,{"ammo":changes}); log+=log2
# verify
cur={c["key"]:c["current"] for c in barber.read(out)["characters"]}
print("AFTER",cur)
assert cur['lucia']['style']['id']=='166fd8f7' and cur['lucia']['colour']['id']=='fc93c855'
assert cur['jason']['style']['id']=='75ed5138' and cur['jason']['colour']['id']=='09002d44'
assert cur['jason']['beard']['name']=='Light Growth'
new=vals(out); lv=levels.read(out)["characters"][0]
for n in targets: assert new[n]==1.0,(n,new[n])
assert new["Weight: hip"]==0.2 and new["Weight: butt"]==0.2 and new["Weight: thigh"]==0.3,new
assert lv["levels"]["muscle"]["value"]==4 and lv["weight"]["value"]==0 and lv["body"]["value"]==16,lv
assert challenges.read_cheats(out)["unlocked"]==62
have2=have_of(out); mask_after={}
for who,code in [('lucia','L'),('jason','J')]:
 mine=[k for k in lab if code in by[k]['c']]; miss=[k for k in mine if int(k,16) not in have2[who]]
 mask_after[who]=(len(mine)-len(miss),len(mine),miss)
manual_raw=pathlib.Path("xbox-save-backup/gta6-xbox-20261222-080239/SARC0014_savedgame/Save_Game_Data").read_bytes()
enc=xboxsave.encode(out,manual_raw,keys); hdr=xboxsave.save_game_header(enc)
d=pathlib.Path("edit-package-v33-rebased-2026-12-22"); d.mkdir(exist_ok=True)
(d/"Save_Game_Data").write_bytes(enc); (d/"Save_Game_Header").write_bytes(hdr)
js2,h2=xboxsave.decode(enc,keys); ok=js2==out
b64len=4*math.ceil(len(enc)/3); chunks=math.ceil(b64len/42000)
print(len(enc),hashlib.sha256(enc).hexdigest(),len(hdr),hashlib.sha256(hdr).hexdigest(),h2.title,ok,h2.checksum_ok,xboxsave.check_save_game_header(hdr,enc),chunks)
assert ok
report=f"""# V33 NPC-swap hair-only exact REBASED (user yes run engine, upload)
Base newest autosave SARC0015 clientFileTime 2026-12-22T01:18:11Z data {len(raw)} B SHA-256 {hashlib.sha256(raw).hexdigest()}; manual SARC0014 clientFileTime 2026-12-21T22:42:23Z EXPECTED_ETAG=0x8DF5FB3BF35B009. Sealed backup xbox-save-backup/SEALED-V33-REBASE-20261222-0202CST/. Upload game fully closed only, load manual, switch character, load again if hair not showing.
- Data {len(enc)} B SHA-256 {hashlib.sha256(enc).hexdigest()}
- Header {len(hdr)} B SHA-256 {hashlib.sha256(hdr).hexdigest()}
- Base64 {b64len} split 42000 = {chunks} chunks SAVE_DATA_00..{chunks-1:02d}; clear stale trailing.
Decode-back "{h2.title}" JSAV identical {ok} checksum {h2.checksum_ok} header {xboxsave.check_save_game_header(hdr,enc)}

## NPC-swap hair-only (Save Garage 1.67.0 charlooks, face/body/outfit unticked)
- Lucia preset s_f_x_rr_salonbelle_00 parts=['hair'] -> Braided locs 166fd8f7 whole hair group + worn + render cache + style row out; custom haircolour fc93c855 Pastel Lilac restored second pass.
- Jason preset g_m_m_san4san_00_hair8 parts=['hair'] -> Thick Wicks 75ed5138 whole hair group + worn + cache + style row out; custom haircolour 09002d44 Jet Black restored; beard Light Growth kept (read back).
- Read back: {json.dumps(cur)}
- Log: {json.dumps(blog)}
Untested on console for these looks (generated); barber/mirror/story hair change may revert. Jason NPC strand colour kits ab69479f/df818bb1 remain beside Jet Black.

## V32 kept / restored
Lucia muscle 4 (5/5 Max Enhanced, had dropped to 3 in play) weight0 body16 Bodybuilder; bodybuilder arms biceps/triceps/forearm/upper arm/shoulder/neck 1.0; weight hip/butt/thigh 0.2/0.2/0.3 (exact .21/.23/.31, kits step .1); outfits preserved from newest save; guns all both, ammo full, cheats 62/62, masks missing {missing} -> {mask_after}.
True infinite ammo cannot store active; max save equivalent only.
Script work-inventory/make_edit_v33_rebased.py
"""
(d/"EDIT_REPORT_V33_REBASED.md").write_text(report); print(report)
