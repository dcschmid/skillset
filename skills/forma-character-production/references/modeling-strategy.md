# Modelling strategy V2.0: reference analysis, method choice, art direction, comparison, recovery

Workflow V2.0 (2026-12-05) replaces the Forma-first rule of V1. It comes from three productions: Mika Blaze (Forma +
Blender, approved), Daniel Stormforge (Forma + Blender, approved after five change rounds) and Tex Rivers (Forma +
Blender refinement failed to reach the sheet; the corrective pass rebuilt components by direct mesh modelling).
Labels used below: **Proven** = held through an approved gate. **Used** = used in production with clean meshes, look
not yet approved. **Failure** = observed failure mode. **Proposed** = not yet tested.

## Contents
- Reference analysis before modelling
- Component modelling plan
- Choosing the method per component
- Authentic low-poly art direction
- Reference comparison: geometry vs presentation
- Iteration limits and failure recovery
- What V1 did and why it changed

## Reference analysis before modelling

Analyse the approved sheet before any geometry (step 1, brief section 2). Use every view the sheet has (front, side,
back, 3/4, face close-ups, expressions; vehicle side / top / front / rear / hero). Measure, do not estimate:

| Item | How to record it |
|---|---|
| Overall silhouette | width per height on the front and side figures (`scripts/profile_cmp.py` gives the reference rows) |
| Head-to-body ratio | head height (chin to crown, hat separate) / figure height, in sheet units |
| Shoulder, waist, hip widths | widths at the three heights, front and side |
| Arm and leg proportions | shoulder–elbow–wrist and hip–knee–ankle heights; forearm and calf widths |
| Facial landmarks | eye line, eye corners and spacing, brow line, nose tip (front and side), mouth corners, chin, ear position, hairline: a gridded head crop in sheet units |
| Head shape and side profile | cheek width, jaw taper, chin, back of skull from the side view |
| Hair and accessories | outer silhouette per view (hair often widens the head: Tex's hair flares to ±34 units at ear height while the face is ±15) |
| Clothing construction | layers, openings, rolled or folded parts, the few folds the sheet draws |
| Vehicle | blueprint widths, wheel diameters and positions, track, wheelbase, cockpit opening, distinctive parts |
| Palette and materials | hex per material role, gloss or flat |

- **Inconsistencies between views** (Tex: the hero image draws bigger front wheels further forward than the
  blueprint) go into the brief with the decision and who took it. Ask the reviewer when the choice changes the look.
- Low-resolution sheets (Tex: figures ~270 px tall) give ~1 unit precision; say so in the analysis.

## Component modelling plan

One short table in the brief (section 3a), written before modelling and updated when a method changes:

| Component | Method | Why | Gate |
|---|---|---|---|
| e.g. kart body shell | Forma (blueprint intersections) | hard surface, matches 3 blueprint views | D |
| e.g. head, face, beard | direct mesh (ring lattice + decal slabs) | organic planes, identity | B |

No further planning documents. The plan is a decision record, not a specification.

## Choosing the method per component

Forma is an available tool, not the mandatory geometry source. Choose per component; hybrids in one asset are normal.

| Component kind | First choice | Evidence |
|---|---|---|
| Vehicle chassis, bodywork, wheels, rims, engine, exhaust, mechanical parts | Forma: blueprint intersections, lathes, booleans | Proven (Mika kart ≈ 92.5; Daniel kart ≈ 89–91, approved) |
| Technical accessories (buckles, badges, holsters, goggles) | Forma or simple direct solids | Proven |
| Body blockout with simple sections (legs, arms, torso) | Forma loft with a section at every outline vertex height, or direct ring lofts | Proven (Nia Gate A: direct ring lofts at every measured height); Used (Tex round 3: Forma loft) |
| Head, face planes, jaw, cheeks | direct mesh: hand-placed ring lattice | Proven (Tex D17 through Gate E, Nia Gate B); Forma intersections + bisects: Proven for Mika, Failure for Tex |
| Facial features (eyes, lids, brows, mouth, beard) | decal slabs projected onto the head (Forma: head ∩ outline; Blender: `mesh_lib.project`) | Proven (Mika, Tex, Nia) |
| Hair | shaped masses + few bold locks (convex hulls or leaf lofts) | Proven (Mika leaf locks, Nia masses + pointed locks); Failure: rectangular hanging slabs (Tex) |
| Hats and headwear | direct mesh: vertex-controlled brim rings with a curl function | Proven (Tex, Gate E) |
| Hands, fingers, gloves | separate shaped fingers, curled; direct mesh when the Forma boxes read as blocks | Proven (Mika; Nia after the anatomical rebuild, see `rigging-and-face.md`); Failure: box fists (Tex), slab fingers and a block palm (Nia before D40) |
| Clothing (collars, scarves, rolled sleeves, vests) | direct mesh rings and shells following the body | Proven (Tex neckerchief and cuffs, Nia jacket and balloon trousers) |
| Footwear | shaft + foot sections lofted, separate sole and heel | Proven (Mika in Forma; Tex and Nia direct) |

Rules:
- Pick the method from the component's kind and the evidence, never because it worked for the previous driver.
- A component can switch method during production (section "Iteration limits"); archive the old part first.
- Keep every method reproducible: Forma sources in `source/forma/`, direct-mesh builder scripts with the master
  (work area while in progress, `source/blender/scripts/` at delivery), one rebuild script that runs them in order.

## Authentic low-poly art direction

Low poly means intentionally simplified geometry where each vertex and face is placed for a reason. It does not mean
assembling a figure from primitives.

Require: a strong individual silhouette; deliberately placed vertices on the landmarks you measured; natural
stylized anatomy (taper, muscle planes, joints that flow); carefully shaped flat facets with intentional flat shading;
polygons where the silhouette and identity need them; a few controlled folds where the sheet draws them; one
consistent game-oriented style.

Avoid (each was seen in production):
- primitive mannequin look: cylinders for limbs, a box torso, blocks for hands (Tex rounds 1–8)
- a generic head with features stuck on; block-like or slab hair
- excessive bevels and blanket subdivision: Tex round 11 bevelled and subdivided every driver part (72.7k triangles)
  and the reviewer still saw the same differences; it hid wrong shapes instead of fixing them (Failure)
- smoothing that hides wrong geometry; polygon inflation mistaken for quality

A bevel is a local design decision where the sheet shows a rounded edge (Proven on karts: 2 segments, 22 mm).

## Reference comparison: geometry vs presentation

- Compare rendered images, side by side with the matching sheet crop: same view direction, same scale (normalised
  figure height), comparable pose, orthographic or long lens (Tex: 120 mm at 8.4 m matched the sheet; a 60 mm lens
  made boots read 5 units taller).
- Neutral, constant lighting for geometry evaluation. The sheet's painted shading may be matched separately for
  presentation; never in the same round as a geometry change.
- Close-ups of identity components: face (front, 3/4, side), hat or hair, hands, footwear.
- Silhouette measurements per round: `scripts/profile_cmp.py` (width per height), silhouette IoU or overlays where
  useful.
- **Separate the claims.** "Geometry improved" needs a geometry measurement or a same-light, same-camera image pair.
  A change of light, contrast, shading or camera is a presentation change and is reported as such (Failure, Tex
  round 4: new lights and lenses raised the self-score while the reviewer still called the model blocky).
- Look at the actual render. Generated code, mesh statistics or a self-score are not evidence of the look.

## Iteration limits and failure recovery

A round = one targeted change, render, comparison. A round is a meaningful improvement when a named deviation
measurably shrinks (profile delta, landmark distance, IoU) or is visibly resolved in the matched comparison, or the
reviewer says so. The reviewer repeating the same complaint ("too blocky", "still different") means the last
round(s) did not improve the point that matters.

1. After **two consecutive rounds without meaningful improvement** on a component, stop changing it. Find the cause:
   wrong proportion, wrong construction method, or presentation only.
2. If the method is unsuitable: keep the best version recoverable (file copy or `_replaced_forma` collection),
   switch the method for that component only, rebuild it, render and compare again.
3. Never answer a shape, anatomy or proportion problem with more bevels or subdivision.
4. If the new method also brings no meaningful improvement within two rounds, stop and ask the reviewer, with the
   comparison images and measurements. Do not start another long sequence on your own.

## What V1 did and why it changed

| V1 (Mika pilot) | V2.0 |
|---|---|
| Vehicle and character in Forma first (steps 3–6, gates G2/G3), Blender refinement after (G4) | method per component; Forma where it fits, direct mesh where organic shape and identity need it; hybrids allowed |
| Gates G2 Forma vehicle, G3 Forma character, G4 Blender masters | Gate D vehicle, Gates A base silhouette / B head and identity / C clothing and final character geometry, Gate E final visual approval (before rigging) |
| "Refine until 90 or a documented Forma limit" | two non-improving rounds → root cause → switch method → still no gain → reviewer |
| One character score (identity 35, body 25, hair/clothes 20, colour 10, art direction 10) | split rubric with critical rows that cannot be compensated by accessories or materials |

Tex Rivers history (Failure, the reason for V2): Forma stage driver ≈ 74; Blender refinement rounds 3–8 reached a
self-score of ≈ 89–90 while the reviewer said "zu klobig, zu eckig" three times; round 11 (bevel + subdivision of all
driver parts) did not change that verdict; the corrective pass (D17) stopped bevel and subdivision and rebuilt head,
face, beard, hat, hair, neckerchief, cuffs and boots by direct mesh modelling (`references/direct-mesh-modeling.md`).
