# V33 preview part B (render only, NO upload) — 2026-12-21
Script: preview-route/render_v33_preview.py (raster route ex render_v30_hair, uncapped girth 0.60-1.85)
Sheets: sheet_v33_main_full.png (Lucia+Jason front/back/side full body),
sheet_v33_detail_torso.png (torso front/back/side + Lucia arms-default contrast),
sheet_jason_wicks_candidates.png (4 candidates torso front). Individuals alongside.

Lucia: Braided locs 166fd8f7 (npc/lucia/s_f_x_rr_salonbelle_00_hair.glb) Pastel Lilac
fc93c855 #b49bd6 approx RGB, outfit, visor 73c480d1 OFF (asserted absent),
Weight hip .21 butt .23 thigh .31, Butt shape .1, rest default, bodybuilder arms
Muscle biceps/triceps/forearm/upper arm/shoulder/neck = 1.0.
Uncapped girths: upperArm 1.18 forearm 1.15 shoulder 1.16 neck 1.13 hip 1.077
thigh 1.066 chest/waist 1.00. Contrast (same .21/.23/.31, arms default): all arm
girths 1.00 — shoulder/upper-arm thickening visible in detail sheet bottom row.
v30-hair Lucia render reused as source model/colour only, NOT as picture: its body
was stale profile sliders + capped girth + torso-only crop, so re-rendered.

Jason: Thick Wicks 75ed5138 NO model exported — never faked exact. Closest rendered
candidates, all Jet Black 09002d44 + Light Growth d1259691, labeled NOT Thick Wicks:
main Tied Locs 2349f3ac (marcel, thick upright shoulder locs) front/back/side full+torso;
shoulder length locs 46f9a75f, Straight locs a258122c, 3 Barrels 7348fd6e torso front.
Long Wicks 7cb47be2 (v30) excluded: rejected, renders short/spiky, old heavy beard.
Old Short stubble 1f9f4954 removed from Jason body files.

Defects (eye-checked):
- Light Growth d1259691 preview model is an inferred stand-in (manifest confidence
  0.45, beardstubble_mr1_000 placeholder): reads sparse stubble + dark soul-patch/
  goatee blob, NOT clean light growth. Do not judge beard shape from this.
- NPC hair kits (Braided locs/Thick Wicks candidates) dropped on game load in V32
  audit; sticking barber fallback was Goddess Box Braids / Skinny Box Braids.
  This sheet previews the desired look, not a sticking save state.
- Hair = unskinned strand ribbons, sparse/spiky, flat diffuse raster (no shadows/
  specular/normal maps); lilac/jet RGB approximate (game carries no RGB).
- Lucia pants waistband jagged black artifact front; Jason shirt back grey patch +
  sleeve hole (prepped outfit/texture artifacts). Tattoos/levels absent, not faked.
- Arms difference real but modest at this girth math (+18% upper arm); .21/.23/.31
  hip/thigh only +7.7%/+6.6% over default, outfit cargos hide much of it.
