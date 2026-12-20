# NPC/ped/hidden hairstyles + facial hair — all visible — 2026-12-20

Source fetched: Save Garage `assets3d/npc/index.json` (1,304 NPC looks, per-look
hair GLB) + manifest looks/garments + engine hairdata/barberdata/storyhair/
charlooksnpc + GTA VI Explorer hair.json. Key fix: npc_index keys are look ids;
join wearer look_id == key (old ped_model join under-mapped 131/112).

## Rendered on user's models (local preview-route/options-2026-12-20/npc-hair-all/)
- Lucia: 184/193 locked kits rendered, 10 sheets lucia/lucia_npc_hair_01..10.png,
  Pastel Lilac, corrected name/wearer/kit per tile, 184 thumbs.
- Jason: 223/231 locked kits rendered, 12 sheets jason/jason_npc_hair_01..12.png,
  hair-slot pieces only, 223 thumbs, map jason/jason_hair_map.csv.
- Facial hair Jason: 8 story beards + 134 unique NPC beard signatures
  (544 looks deduped) rendered beard-only, 8 sheets jason_beards_hidden_01..08.png.
  Hidden not-sold barber beard ca300f9a: NO MODEL, tile named, not faked.
  Lucia facial hair: none (0 beard pieces / 512 looks).
- Wigs: 0 NPC kits named wig; story bob wigs in Lucia set. Dreads/locs rendered
  where mapped; unmapped below include Kill monger dreads.

## Exact remaining NO MODEL (17 hair + 1 beard), sources searched per kit
Lucia 9: 04be57a4 Braided knot, 09ab6f99 Wavy bun, 13501785 Curly afro,
5321e0f8 Straight bun, 87980483 Braided cornrows 2, bb0121e5 Wavy ponytail 2,
d60b83ae Straight cornrows, f653d90c Curly afro puffs, fb38c36c Straight buzz.
Jason 8: 0c6e6288 barrel Twist bun, 1081af08 medium wicks, 2e3c75eb messy bun
locs, 75ed5138 Thick Wicks, 8dd3af92 2 barrels, ba178a12 Twisted locs,
c2ac4dc2 Straight cornrows, ee257325 Kill monger dreads.
All are San4San/PTT *_hairN variant looks never exported to npc_index; Explorer
model names recorded in unmapped_audit.json (14 single-candidate, 3 ambiguous).
Fix route: re-export *_hairN looks via SixNG npc161 route / groom ids from own
install. Base-ped files NOT substituted (different hairstyle).
Beard ca300f9a no model in manifest/npc assets.

## Defects
Per-look combined GLB: Lucia brows included lilac; 4 Lucia kits brows-only
labelled NO HAIR STRANDS; Jason hair isolated exact by node name. Beard dedupe
by strand signature can merge/split. Hair colour approximate, tattoos absent,
preview never exact. Scripts render_lucia_npc_hair.py / render_jason_npc.py,
catalogue.json + unmapped_audit.md/json in npc-hair-all/.
