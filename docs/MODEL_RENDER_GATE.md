# Model render gate — no broken model is ever shown as done

Standing rule (owner, 2026-12-17, after repeated defective renders).
Applies to every character/model render, screenshot, comparison sheet and
video frame shown to the owner, in every lane. A render that fails any
check below is not shown as a result, not called fixed, and not used for
a ranking or a pick. It is fixed, or the exact source absence is proven
(see "Fail" below). There is no third option.

## The gate — every render, every time

1. **Source-true and complete.** The render is built from the model's own
   source parts, all of them: eyes (both, correct colour/placement),
   hair (her own style and colour, strands actually drawn, not a cap or
   a borrowed style), brows/lashes/teeth where the source has them,
   tattoos/decals/overlays exactly where the source puts them, areolas
   and skin detail as the source texture carries them, every body part
   present (head, torso, arms, hands, legs, feet) with source topology —
   no missing, swapped, stretched, crumpled, inside-out or
   wrong-character parts, no placeholder/grey/unstyled materials, no
   texture from another model.
2. **Nothing obstructs the model.** No UI, labels, panels, other models,
   props, scenery, censor blocks or cropping covering any part of her.
   Full body in frame, head to feet, with margin. Comparison sheets
   never substitute for individual renders.
3. **Individual and high quality.** One model per image, large in frame,
   zoomable without going soft: the delivered file itself is high
   resolution (not a thumbnail, not a downscaled sheet cell), front /
   side / back at minimum for a body claim.
4. **Eye-checked at zoom before sending.** The agent who renders opens
   the actual delivered files and zooms, at minimum: **face** (eyes,
   hairline, brows, mouth), **chest** (shape, areolas, texture, tattoo/
   decal placement), **hips/pelvis** (shape, seams, tattoo placement,
   clipping), **back** (hair fall, back/butt shape, seams). Also hands,
   feet and any area the change touched. A file existing, a script
   exiting 0, or a triangle count is not a check.
5. **Named and measured honestly.** The model is labelled with her real
   name and record id. Any size/body claim cites the measured data
   (slider values/score, mesh measurement) — never eyeballing a render,
   and never a ranking built on renders that did not pass this gate.
   People/ambient models have no slider data; their shape claim comes
   from the gate-checked mesh only, stated as such.

## Fail = fix, or prove the source absence exactly

- Any defect found at zoom (missing eyes/hair/tattoos, wrong parts,
  clipping, holes, stretched topology, obstruction, low resolution):
  fix the render pipeline/parts and re-render, then re-check at zoom.
  The defective image is never sent as progress, never sent "for
  reference" beside a claim, and never described as fixed, close, or
  good enough.
- If a part/detail genuinely does not exist in the source data, prove it
  exactly before saying so: name the files/records searched, the kit ids
  involved, and what is there instead (e.g. "no body-paint kit exists in
  the searched data; the dancer's pelvic tattoo is in her unnamed
  outfit-piece texture, kit ids …"). "Not on this machine", "couldn't
  find it" and "the tool dropped it" are not proof.
- If the fix needs a part from elsewhere, fetch the source-true part
  (owner's repos first, then the game's own data) — never substitute a
  lookalike, another character's part, or hand-made geometry and present
  it as hers.

## Reporting

- Lead with the gate-checked render(s) or with the exact defect and the
  fix in progress. Percentages and rankings move only on gate-passed
  proof.
- State per model: id, views delivered, zoom checks done (face / chest /
  hips / back), and any source absence proven. If a check was not done,
  say so plainly instead of implying it was.
