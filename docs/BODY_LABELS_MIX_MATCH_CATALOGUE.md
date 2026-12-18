# Body labels + mix-and-match catalogue — Lucia & Jason (2026-12-18)

Owner question: every Muscle / Body Fat / Body Shape label in the character
profile (Low, Medium, High, Max, Max Enhanced, Bodybuilder, Ripped…), what
each looks like per body part, and every changeable body part labelled in
the repo to mix and match.

Sources: Save Garage source (`engine/levels.py`, `docs/physique-notes.md`,
`engine/bodysliders.json` — 35 sliders), in-game Fitness app / Jason &
Lucia tab reports (NiaMeowDB body guide, read 2026-12-18:
https://meowdb.com/gta6/body), and this repo's preset docs. Labels not
seen on screen are marked NOT SEEN — never invented.

## The key point: labels are whole-body, sliders are per-part

Two separate systems stack on the same body:

1. **Profile labels (whole body only).** The Fitness app / pause profile
   names ONE Body Shape from two whole-body lines: **Muscle** and
   **Body Fat**. There is no "Bodybuilder torso" or "Ripped legs" label —
   Bodybuilder is not a body part you can pick for the arms while the
   lower body stays something else. It is the name for the whole-body
   combination Muscle = Max Enhanced + Body Fat = Low.
2. **Body sliders (per part, editor layer).** 35 independent controls
   (chest, arms, waist, butt, hips, thighs, calves, back, neck…) written
   by Save Garage into the look records. These ARE mix-and-match per part
   and stack on top of whatever profile label the levels give. This is
   how Lucia got buff arms with a reset lower body (V18/V19) while her
   profile read Bodybuilder from her levels.

So: pick a profile label for the overall build, then pick slider values
per part on top. Neither replaces the other.

## Muscle line — every label

Muscle follows the Strength level. Jason: Strength 1–4. Lucia: Strength
1–4 normally, **5/5 only via the Making Gainz steroids** (Chapter 4),
which is the only route to Max Enhanced seen so far. Jason has no
Max Enhanced.

| Muscle label | Strength | Save body value part (4 × strength index) | Look |
|---|---|---|---|
| Low | 1/4 (index 0) | 0 | Base build, no added muscle |
| Medium | 2/4 (index 1) | 4 | Lightly toned, arms/shoulders fill out |
| High | 3/4 (index 2) | 8 | Clearly muscular, defined arms/back |
| Max | 4/4 (index 3) | 12 | Biggest normal muscle, health bar maxed |
| Max Enhanced | Lucia 5/5 only (index 4) | 16 | Past the normal cap; Bodybuilder when fat is Low |

Note (Save Garage physique notes): Jason's outfit presets already carry
heavy upper-body muscle (back 0.9, biceps 1.0, shoulder 0.75…) at every
strength, so he looks muscular even at Low. Lucia's outfit presets carry
almost no upper-body muscle, so her visible muscle comes mostly from the
slider layer — which is why her arms read buff from sliders while the
label comes from levels.

## Body Fat line — every label

Body Fat follows the weight level (0–3), moved by eating into Calorie
Surplus + sleeping (up one step a night), Calorie Deficit / cardio (down).

| Body Fat label | Weight level | Look |
|---|---|---|
| Low | 0 | Lean face, flat stomach |
| Medium | 1 | Slightly fuller face/waist |
| High | 2 | Rounder face, soft belly |
| Max | 3 | Double chin, round belly, thickest neck/waist |

There is no "Max Enhanced" fat label seen; Max is the top.

## Body Shape names — full 5 × 4 matrix

12 names seen on screen. 8 combinations not seen yet (nobody has
photographed them; the game may still name them — do not guess names).

| Muscle \ Fat | Low | Medium | High | Max |
|---|---|---|---|---|
| Low | **Lean** | **Average** | **Heavy** | **Overweight** |
| Medium | **Athletic** | NOT SEEN | NOT SEEN | **Overweight Athletic** |
| High | **Ripped** | NOT SEEN | NOT SEEN | NOT SEEN |
| Max | **Shredded** | **Strong** | **Heavy Strong** | **Overweight Strong** |
| Max Enhanced (Lucia) | **Bodybuilder** | NOT SEEN | NOT SEEN | NOT SEEN |

Seen weights (profile): Lucia Lean 120 lb, Heavy 134 lb, Overweight
142 lb, Bodybuilder 139 lb (63 kg), Heavy Strong 149 lb. Jason Lean
200 lb, Athletic 208 lb, Overweight 215 lb, Ripped 217 lb, Shredded
220 lb (100 kg), Overweight Strong 237 lb. Heights fixed: Lucia 5′3″,
Jason 6′1″.

Answering the owner's examples directly:
- **Ripped** = Muscle High + Fat Low (Jason Strength 3/4). One step
  below Shredded.
- **Bodybuilder** = Muscle Max Enhanced + Fat Low, Lucia only,
  Strength 5/5. There are not several Bodybuilder variants seen; the
  Medium/High/Max fat versions are NOT SEEN. At top strength the game
  itself forces fat back to Low (Making Gainz took Lucia's weight down
  as it gave Strength 5), and Save Garage will not write fat above Low
  beside top strength — game-written saves never hold that combination
  and past-scale bodies draw low/stuck. So Bodybuilder + fat is not a
  safe save state today.
- **Max** exists on both lines; **Max Enhanced** only on Muscle, only
  Lucia.

## Per-part sliders — the mix-and-match layer (35 controls)

Same 35 controls for Lucia and Jason (Save Garage `bodysliders.json`).
Muscle sliders 0.0–1.0 in 0.2 steps (6 stops). Weight sliders −1.0–1.0
in 0.1 steps (21 stops; negative = slimmer than base). Pick any value
per part independently; one active set per character, changed by save
edit + reload (see BODY_SHAPES_SELECTABLE_IN_GAME.md — shapes cannot be
made selectable in the wardrobe).

### Chest
- Chest: volume −1..1 · Chest: height −1..1 · Chest: lift −1..1
- Muscle: chest 0..1 · Weight: chest −1..1
- Warning from V8: all three chest controls also move the upper
  stomach; triple-max distorts it even with belly weight 0.

### Arms / shoulders
- Muscle: biceps, triceps, forearm, upper arm, shoulder — each 0..1
- Weight: forearm, upper arm, shoulder — each −1..1
- Buff-arm recipe in use (V18+): all five muscle 1.0.

### Waist / stomach / back
- Weight: belly −1..1 (DEPTH — +0.5 already read pregnant, V7 rejected)
- Weight: obliques −1..1 (waist WIDTH)
- Muscle: belly 0..1 (abs) · Muscle: obliques 0..1
- Muscle: back 0..1 · Weight: back −1..1

### Butt / hips
- Butt: shape 0.1..1.0 (main projection) · Muscle: butt 0..1 ·
  Weight: butt −1..1 (fat layer)
- Hip: height −1..1 · Muscle: hip 0..1 · Weight: hip −1..1

### Legs
- Thigh: upper width 0..1 · Muscle: thigh 0..1 · Weight: thigh −1..1
- Muscle: calf 0..1 · Weight: calf −1..1

### Neck + unnamed
- Muscle: neck 0..1 · Weight: neck −1..1
- Other: control 2651eb30 −1..1 · 7de8f05d 0.2..1 · b0eae798 0..1
  (unnamed in the editor, in-game effect unknown — leave at preset
  values unless testing on a throwaway slot)

## How to order a mix (examples)

Say it as label + parts, e.g.:
- "Bodybuilder label, buff arms, lower body reset" = current V18/V19.
- "Shredded Jason, arms max, belly weight −0.5" etc.
- Saved named presets already in repo: Fat Lucia, BBL Skinny Waist,
  Strong Lucia (V10/V11), V17 current, V8 (rejected upper body),
  Obese Pregnant (rejected — do not reuse).

## The 35 sliders — full numbered list (owner asked 2026-12-18)

Count check: **6 shape + 14 Muscle + 12 Weight + 3 Other = 35.**
The 12 body areas named in chat (chest, arms, shoulders, belly,
obliques, abs, back, butt, hips, thighs, calves, neck) are areas, not
sliders — most areas have both a Muscle slider and a Weight slider.

### Shape sliders (6)
1. Butt: shape — 0.1..1.0, 10 stops
2. Chest: height — −1..1, 11 stops
3. Chest: lift — −1..1, 11 stops
4. Chest: volume — −1..1, 21 stops
5. Hip: height — −1..1, 11 stops
6. Thigh: upper width — 0..1, 11 stops

### Muscle sliders (14) — all 0..1, 6 stops each
7. Muscle: back
8. Muscle: belly (abs)
9. Muscle: biceps
10. Muscle: butt
11. Muscle: calf
12. Muscle: chest
13. Muscle: forearm
14. Muscle: hip
15. Muscle: neck
16. Muscle: obliques
17. Muscle: shoulder
18. Muscle: thigh
19. Muscle: triceps
20. Muscle: upper arm

### Weight sliders (12) — all −1..1, 21 stops each
21. Weight: back
22. Weight: belly (depth, not width)
23. Weight: butt
24. Weight: calf
25. Weight: chest
26. Weight: forearm
27. Weight: hip
28. Weight: neck
29. Weight: obliques (waist width)
30. Weight: shoulder
31. Weight: thigh
32. Weight: upper arm

### Other controls (3) — unnamed in editor, effect unknown
33. Other: control 2651eb30 — −1..1, 11 stops
34. Other: control 7de8f05d — 0.2..1, 5 stops
35. Other: control b0eae798 — 0..1, 11 stops

No pose asset exists for the 3 Other controls, so they cannot be
rendered in isolation; leave at preset values unless testing throwaway.

## Pictures

Isolated renders (2026-12-18, local
`chimera-save-garage/slider-renders-2026-12-18/renders/`): Lucia base
body at neutral default, then each of sliders 1–32 at max ALONE with
everything else default — front/back/side per slider, named
`lucia_NN_<slider>_max_<view>.png`, plus `lucia_00_default_neutral_*`
for comparison. Whole-body named shape poses also rendered
(thin/regular/toned/muscular/heavy/heavy-extreme/muscle-heavy/
muscle-thin/belly/belly-muscle/belly-thin/half-heavy/half-thin/
dancer-female). These use Save Garage's own per-slider pose assets on
the base body: the changed part is true to the pose data, but this is
NOT his shaped Lucia (no tattoos/pink hair/slider stack) and viewer
proportions can compress vs in game — defects named when shown.
In-game profile/Fitness screenshots of the 12 named shapes are at the
NiaMeowDB guide above.
