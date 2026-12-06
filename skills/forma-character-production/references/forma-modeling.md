# Forma modelling techniques (steps 3–7, components the plan assigns to Forma)

Proven on the Mika Blaze pilot with Forma 0.4.2 (`forma eval --strict --scene`). Operators below are Forma-Pipe; read
the `forma` skill for syntax. Every snippet is a pattern to adapt to the new sheet, never geometry to copy.

Since V2.0 Forma is one modelling method among others, chosen per component in the component plan
(`references/modeling-strategy.md`). It stays the first choice for vehicles, wheels, mechanical and technical parts
and accessories. The character techniques below worked for Mika; for Tex Rivers the same approach (intersections,
octagon lofts, bisects, later bevel + subdivision in Blender) did not reach the sheet's organic face, anatomy, hair
and clothing, and those components were rebuilt by direct mesh modelling (`references/direct-mesh-modeling.md`).

## Contents
- Source layout, units and axes
- Blueprint intersections (the main technique)
- Lathes, booleans, mirror, chamfers
- Character: head and face, individual facial features, hair, body and clothing, hands, boots, accessories
- Vehicle: body shell, wheels and rims, engine and exhaust, decals and lights, separable parts
- Materials and palette
- Previews, comparison and the Forma renderer's light
- Reproducibility and what Forma cannot do

## Source layout, units and axes

- One `.forma` file per asset: `<slug>_driver.forma`, `<slug>_<vehicle>.forma`. One named top-level assignment per
  part; the part name becomes the glTF node name (`--scene`) and later the Blender object name. Name parts by what
  they are (`boot_cuffs`, `exhaust_tips`), because every later check and weight region refers to them.
- Model in **sheet units**: measure coordinates directly off the reference crop (e.g. 1 unit = 1/100 of the turnaround
  crop height). Convert once at the end with a single scale factor per asset (`k = 0.184` driver, `k = 0.3` kart),
  applied to every part in a block at the bottom of the file. Never mix units inside the file.
- Axes while modelling: X lateral (character's left = +X), **front = −Y**, Z up, ground at z = 0. `--scene` exports
  glTF Y-up with the front facing +Z, which is what Blender and the engine import.
- Pose: relaxed A-stance (arms ~25° out), elbows and knees slightly bent. Straight limbs gave a stiff silhouette and
  worse skinning later.
- Section comments per body region (`# ---------- HEAD ----------`). Keep a header comment with units, axes and
  the palette.

## Blueprint intersections

A part = `intersect` of 2–3 `extrude2d` silhouettes, each rotated into its view, then `bisect` planes for facets:

```
torso = extrude2d([...front outline...], -1, 1) | rot(90,0,0)                    # front view (XZ)
  | intersect(extrude2d([...side outline...], -1.2, 1.2) | rot(90,0,90))         # side view (YZ)
  | intersect(extrude2d([...top section...], 5.0, 7.5))                          # top view (XY), z range
  | bisect(normal=(0.77,-0.26,-0.59), offset=-4.15) | bisect(normal=(-0.77,-0.26,-0.59), offset=-4.15)
```

- Trace outlines straight from the sheet views; every vertex is a measurement. This is what made silhouettes match
  in all views at once (kart body, head, torso, hips, boots, hair masses).
- Mirror bisects in pairs (`±x` normal) for symmetric facets. Use bisects to cut the planes the sheet shows
  (cheek planes, nose ridge, cowl ridges); they keep every face flat.
- Where the sheet's side and top views disagree, pick one, write the compromise into the brief and the report.

## Lathes, booleans, mirror, chamfers

- `revolve([...profile...], segs=6..12)` and `cyl(r, h, segs=…)` for limbs, neck, boot shafts, tyres, exhaust pipes.
  6–8 segments for body parts, 12 for wheels. Rotate a 12-gon by `rot(0,0,15)` so a flat tread face sits on the ground.
- `scale(1,1.18,1)` after a lathe gives oval sections (thighs, shafts) without extra segments.
- `add`, `cut`, `mirror(x)`, `bevel(sharp, d)` / `bevel(vertical, d)` for chamfers, recesses and symmetric pairs.
  `radial(n, r=0, axis=z)` for spoke openings.
- A part built from several pieces is one `add` chain, so it stays one node with one material.

## Character

**Head and face shape.** Head = front ∩ side ∩ top silhouette, then 6–8 mirrored bisects for jaw, cheek and temple
planes. Model the chin and lower face *vertical or forward-facing*: Forma's renderer lights from the front-above, so a
downward facet renders at ~40 % brightness (front facet ~77 %) and reads as a dark jaw. Fix with geometry, not colour.

**Individual facial features (decal shells).** Every feature is the head surface itself, cut to the feature outline
and pushed out a few millimetres, so it follows the facets and never floats:

```
irises = head | intersect(extrude2d([...outline in front view...], 0.2, 2) | rot(90,0,0) | mirror(x))
  | move(0,-0.035,0) | mat("iris", color=(...))
```

- Layer order = push distance: white (−0.02) → iris (−0.035) → pupil (−0.04) → lashes (−0.045) → glint (−0.05).
- Features to build as separate parts: eye whites, irises, pupils, glints, upper lash line, lower lash line, brows,
  nose shade, mouth, lower lip. Separate parts are what make expressions and Blender decal edits possible later.
- Identity lives in the outlines: eye shape and tilt, lash flick, brow thickness and angle, mouth asymmetry, chin
  width. Trace them from the sheet's face close-up for each driver; do not reuse another driver's outlines.
- Things that failed: cheek blush (read as scars at full-body scale); too many small face facets (mask-like).
- Scale the whole head group together around the chin (`move | scale(1.07,…) | move`) when the sheet's head is
  bigger than measured; list every head part in that block.

**Hair.** Build masses first (cap and fringe = scaled copy of the head ∩ a hairline silhouette), then locks:

- Lock = two stacked 4-sided cones, flattened (`scale(1,0.4,1)`): narrow root → widest → point (leaf shape), each
  rotated to lie on the head surface. Straight spikes read as a "hedgehog"; leaf locks read as hair.
- Few, bold locks beat many small ones (two swept fringe locks replaced four). Add nape strands so side and back
  views do not read as a helmet.
- Ponytails / tails / buns: a core plus curved locks (each lock 3 segments, changing direction). Keep it in a
  separate part: it gets its own bones and clearance limits later.
- A union can leave a zero-area sliver; nudging a core radius (+0.01) removed it.

**Body and clothing.** Torso, hips, jacket as blueprint intersections; clothing layers as scaled copies of the body
(`torso | scale(1.10,1.24,1.0) | intersect(box(...))`), trims and panels as `body ∩ region` shells scaled 3–5 % out.
Give the side profile an S-curve (chest forward, lumbar curve, seat). Legs = thigh + shin lathes with a slight knee
bend; side panels and piping = the same lathe ∩ a wedge, scaled out.

**Hands and fingers.** Four separate bevelled boxes per hand plus an angled thumb, slightly curled; gloves as a cuff
cylinder plus a bevelled palm block. Turn the hand group so the backs of the hands face forward in the front view (the
pilot needed 35° about the forearm; edge-on hands read as sticks). Two finger segments per finger are enough for the
rim grip later; model the fingers separate so they can be weighted separately.

**Boots / footwear.** Upper as side ∩ top silhouette with 5 chamfer bisects, toe cap and lower band cut *from the foot
itself*, separate sole and heel block with a visible arch gap if the sheet shows one. A flat slab foot was the most
criticised part of the pilot's first pass.

**Accessories.** Earrings, goggles, belts, buckles: simple solids (`cyl … segs=6` lenses, boxes with cuts) placed
on the surface; things that sit on the head go into the head scale block.

## Vehicle

**Body shell.** Nose / cowl = side profile ∩ top outline ∩ front section, then many mirrored bisects (the pilot nose
used 18) for an angular, faceted shell; recesses (cockpit opening, headlight sockets) by `cut`. Pods and fenders the
same way, mirrored. Keep body parts separate from wheels and steering: they get separate bones.

**Wheels and rims.** Tyre = 12-sided lathe with chamfered shoulders and an outer recess for the rim; rim = dished
lathe with a lip and a protruding hub, spoke openings by `radial` cuts. Build one wheel at its position, derive the
other three by `rot(0,0,180)` and `move`. Wheel names follow the vehicle convention: **left = the driver's left (+X)**;
Forma's "fl" at the viewer's left had to be renamed in Blender. Leave room around the front wheels for ±20° steering
(the pilot body first allowed only ±8°).

**Engine and exhaust.** Engine = bevelled box + head prism (bisected) + grille (cut slots) + separate dark vent
inserts. Exhausts = 6-sided pipes, collars and hollow tips (`cyl | cut(cyl)`), angled with one `rot` and mirrored.

**Decals and lights.** Same shell technique as facial features: `shell ∩ outline`, pushed out 2–7 cm in sheet units.
Lights in their own material (emission is added in Blender) and in a dark bezel shell one step behind them.

**Cockpit.** Leave space for the seated driver: seat, steering column at the sheet's angle, room for legs and feet
(the pilot later needed a hidden foot tunnel; plan it in the shell).

## Materials and palette

- `mat("role_name", color=(r,g,b), metallic=…, roughness=…)` per part. Name materials by role (`jacket_red`,
  `trim_gold`), not by part. The pilot passed sRGB hex / 255 (`#C8201E` → `(0.784,0.125,0.118)`) and recorded the
  hex of every role in the brief.
- Forma writes those numbers unchanged into `baseColorFactor`, which glTF defines as **linear**, so the raw Forma GLB
  renders washed out. In Blender (step 8, technical finish) every base colour is converted sRGB → linear (measured: jacket red 0.784 →
  0.577, hair red 0.74 → 0.507 in the final export). Do the conversion once, for all materials, and compare the render
  with the sheet afterwards.
- Use the driver's own sheet palette. Reusing Mika's red/black/gold is only allowed where the new sheet shows it.
- No emission or textures in Forma; add emission in Blender.

## Previews, comparison and the Forma renderer's light

- `forma render` draws only the last part in four fixed panels. `scripts/forma_previews.py SOURCE OUT --kind
  character|vehicle [--closeup head,eyes,...]` renders the union of all parts into front / side / back / 3/4 (+ top and
  rear for vehicles, + face close-ups), cropped.
- Compare with `scripts/contact_sheet.py OUT.png ref_crop.png front.png side.png ...` (reference first) and *look at
  it*. Score only from that image (quality-gates.md).
- Every iteration: edit → render → compare → write down the 3 largest deviations → fix the largest first.

## Reproducibility and what Forma cannot do

- Rebuilds are not byte-identical (vertex order, coplanar triangulation change). Prove a source still matches its
  approved export with `scripts/forma_rebuild_check.py SOURCE.forma forma_export/<slug>_driver_forma.glb`
  (surface identity per part). Keep that approved export in `source/forma/forma_export/`.
- Strict mode per part: watertight, 0 non-manifold, 0 boundary, 0 degenerate. A preview union may be non-strict.
- Forma has no sculpting, vertex editing, emission, textures; subdivision made shapes lumpy and shrank them. Measured
  from Forma alone: hard-surface vehicles ≈ 79–90 (Tex kart ≈ 79, Mika kart ≈ 88–90), characters ≈ 74–90 (Tex ≈ 74,
  Mika ≈ 83–90). The organic gap (face planes, joints, hair, cloth) does not close by refining or bevelling Forma
  parts: after two non-improving rounds switch those components to direct mesh modelling (modeling-strategy.md)
  instead of burning iterations in Forma or in Blender modifiers.
