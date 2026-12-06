# Known problems and proven solutions

Every row happened in a real production: the Mika Blaze pilot (driver 01) unless marked **[Daniel]** (driver 02,
Daniel Stormforge, five change rounds after delivery), **[Tex]** (driver 03, Tex Rivers, corrective pass) or
**[Nia]** (driver 04, Nia Solara, the first full V2.0 production, four hand rounds after delivery). Every fix held to
delivery (Tex: Gate E and G9 approved 2026-12-05; Nia: G9 approved 2026-12-06) unless marked Failure. Check here
first when something looks wrong.

## Contents
- Modelling method and art direction
- Forma
- Blender refinement
- Rigging and face
- Animation
- Export and archive
- Process

## Modelling method and art direction

| Problem | Solution that held / status |
|---|---|
| [Tex] Reviewer said "zu klobig, zu eckig" three times while the self-score rose to ≈ 89–90 | the self-score followed light and camera changes, not shape; separate geometry from presentation, measure silhouettes (`profile_cmp.py`) |
| [Tex] Blanket bevel + subdivision of all driver parts (72.7k tris) still "different" | Failure: modifiers hide wrong shapes; stop after two non-improving rounds, rebuild the component by direct mesh modelling |
| [Tex] Box cross-sections from front ∩ side extrusions read chunky | lofts with a section at every outline vertex height (octagon / 12-point rings) |
| [Tex] Face built from Forma solids read like a mannequin | hand-placed ring lattice with a ring per landmark height, decal slabs projected onto it |
| [Tex] Eyes round and childish, brows thin | narrower sclera, heavy upper-lid slab, angular thick brows |
| [Tex] Hair as rectangular hanging slabs | shell cap + few bold hull locks; measure the hair silhouette per height first (sheet flared ±34 at ear height) |
| [Tex] Hat brim from front ∩ side bands | vertex-controlled brim rings with separate side lift, front dip and rear droop |
| [Tex] Rendering with a 60 mm lens made boots read 5 units taller | review cameras with a long lens (120 mm at 8.4 m) at the sheet's elevation |
| [Tex] Colours drifted away from the sheet swatches to match renders | keep exact swatches, adjust light instead; the reviewer decides colour exceptions |
| [Daniel] Wheels looked "chunky" and the wing "broad" in eyeballed crops | measure in sheet pixels before editing: the wheels matched, the wing plate depth was the cause |

## Forma

| Problem | Solution that held |
|---|---|
| `forma render` shows only the last part | `forma_previews.py`: preview-only union rotated into the fixed panels |
| Colours washed out after import | Forma writes sRGB numbers as linear `baseColorFactor`; convert sRGB → linear in Blender |
| No emission / textures in Forma | add emission in Blender (`KHR_materials_emissive_strength` on export) |
| Subdivision lumpy and shrinking | not used; facets come from `bisect` planes |
| Spiky "hedgehog" hair | leaf-shaped locks (narrow root, widest, point), fewer and bolder |
| Head reads as a helmet from side / back | nape strands and a broken hair outline |
| Blush reads as scars at full-body size | remove it; identity from eyes, brows, mouth outlines |
| Dark lower face in previews | renderer lights from front-above; make chin / lower face vertical, do not recolour |
| Hands look like sticks in front view | turn the hand group (pilot 35° about the forearm) so the backs face forward |
| Flat slab feet | sloped instep, toe cap from the foot itself, separate sole and heel, arch gap |
| Zero-area sliver from a union | nudge a radius (+0.01) in Forma, or split the face at the collinear vertex in Blender |
| Rebuild not byte-identical | compare surfaces per part (`forma_rebuild_check.py`) |
| Sheet views contradict each other | choose, document the compromise in the brief and the report |

## Blender refinement

| Problem | Solution that held |
|---|---|
| Laplacian smoothing folded the knee | convex envelope between the joint rings; panels follow by displacement transfer |
| Joint loops change the shape | bisect inside existing flat facets (≤ 3 µm change) |
| Armpit opens at high arm raise | hidden filler geometry (2 × 80 triangles) |
| Steering only ±8° before the wheel hits the body | wider front track + EXACT boolean of the swept tyre on the individual parts |
| [Tex] Front tyres need ±30° contact-free (reviewer) | narrow the hood below the tyre top, vertical wheel-well cut, fenders above the tyres, axle notch; measure gaps per angle (17 → 48 mm at 30°) |
| [Tex] A boolean cut nearly removed a decorative block | move decorative parts inboard of the swept tyre volume before cutting |
| [Tex] Empties placed before `view_layer.update()` displaced wheels | update the view layer before setting `matrix_parent_inverse` |
| [Daniel] Validators tested stale geometry after a kart edit | hidden Forma collision proxies (`*_forma`) must be edited with the exported meshes |
| Boolean fails on merged groups | run it on the single Forma parts (merged shells overlap) |
| No foot room in the cockpit | hidden foot-tunnel boolean under the bodywork, invisible from outside |
| Face edit makes decals float or sink | move in the image plane, BVH-project back with the original offset |
| Brow edit touched the lashes | check decal pairs for overlap after every face edit |
| AgX turned the reds orange | view transform Standard |
| Wheel names mirrored | left = driver's left = +X in Blender |

## Rigging and face

| Problem | Solution that held |
|---|---|
| Arms cross at ±90° wheel rotation | steering ratio 3:1 (±60° wheel for ±20° wheels) |
| Rim runs through the palm | palm on the rim surface, finger curl fitted to the rim tube |
| Hair / tail into the seat | Limit Rotation per bone, influence tied to `in_kart`; sweep test |
| Lids push through irises in expressions | sequential shape keys (gaze first, then lids; smirk removed before mouth opens) |
| Corrective drivers vanished | re-running the face-driver script replaces all shape-key drivers; re-run the corrective script after it |
| Hip corrective pushes the seat into the hips | cap the hip corrective at 1.0 |
| Elbow still collapses past ~120° | limit of linear skinning; accept and document, or add twist / helper bones |
| [Daniel] Seat validated in 5° steer steps hid a 0.3 mm knee contact at ±1° | validate seated clearance in ≤ 2° steps, keep ≥ 5 mm knee room |
| [Daniel] Upright seat cannot reach a 3:1 steering wheel at full lock | keep the sheet's upright seat; trunk lean + chest turn offsets scaled by steer in `pose_library` |
| [Daniel] Seat optimiser stuck on the grip (coordinate descent) | random search for the grip; steer sweep ≥ 7 steps with margins (8 mm wheel, 5 mm nose) |
| [Daniel] Scaling a finished driver | scale mesh, all shape keys, edit bones (read all heads / tails first), location fcurves, driver divisors, landmark texts; verify evaluated meshes of unchanged clips before / after |
| Scaled vehicle armature misplaces meshes on glTF reimport | keep armature scale 1.0; export applies it if not |
| [Nia] Leg IK shifted the rest pose 1.38 mm (splayed legs) | align thigh / shin roll to the IK hinge axis of the leg plane → 0.0004 mm |
| [Nia] Grip was a hook over the rim (reviewer wanted better) | enclosed grip, fingers wrap the outer side, `corr_grip_L/R` for the rigid palm block |
| [Nia] A hand that left the wheel kept its grip corrective | per-hand switches `grip_L` / `grip_R`, keyed in every release |
| [Nia] An enclosing fist cannot open on a thick rim (roots sweep ≥ 11 mm through it in 98 tested directions) | staged opening inside declared transit windows (≤ 30 mm for ≤ 0.2 s); accept the remaining transit |
| [Nia] Two hand rounds rejected ("nicht anatomisch korrekt"): poses tuned on a hand with a 55–64 mm block palm and the thumb along the index | measure the hand in its bone frame first, rebuild palm and thumb to human proportions (`rigging-and-face.md`) |
| [Nia] Grip optimiser put the thumb at 124° flexion; a silent clamp kept 31° while the report said 20° | hard joint limits in every preset and search; clamp only on an explicit flag and log it |
| [Nia] Palm-side test returned the wrong side after a pre-curled finger rest | bend index MCP and PIP for the test |

## Animation

| Problem | Solution that held |
|---|---|
| Hand jumped 14 cm in 2 frames | sort keys by time before expanding |
| Hand flipped up to 178° per frame | interpolate hand orientation as quaternions |
| Euler channels wrap | unwrap by 2π when recording; blend on the nearest branch |
| Toes in the floor, feet sliding | heel raise about the ball of the foot, toe segment kept flat |
| Foot IK misses up to 16.6 mm | leg reach guard lowers the pelvis; use the computed target, not the stale bone matrix |
| Eyes hidden by goggles / hair when the head bows | head ≤ ~15°, lower trunk and shoulders instead |
| Glove / sleeve through the rim on release and regrip | open fingers before lifting; regrip from above, close on the rim |
| Hair / back touching seat on the approved vehicle | clearance pass, smoothed over time, loops kept closed |
| Reactions invisible at game distance | roughly double the amplitude (accelerate 9° → 19°, brake 12.5° → 25°) |
| One-shot → loop pop | blend all (or the secondary) channels onto the next loop's first frame over the last 0.3–0.4 s |
| [Nia] Podium step: static balance pushed the pelvis 17–22 cm, the leg guard dropped it (IK errors up to 133 mm) | declared dynamic windows during single-leg phases, keyed pelvis shifts, arm counter-swing |
| [Nia] Feet slid 8–10 mm between standing clips | one shared standing foot placement for stance, victory and jubilation |
| [Nia] Hip fist pushed into the jacket while the torso leans | clearance per pose (Nia: 78 mm) and keys further out in leaning beats; validate every clip that starts from the stance |

## Export and archive

| Problem | Solution that held |
|---|---|
| Constraints / drivers not in glTF | bake every frame, mute constraints, remove drivers before export (`bake_export.py`) |
| Gameplay nodes animated in the vehicle clip | strip `root`, `wheel_*`, `CTRL_wheel_spin` channels (`glb_strip_channels.py`) |
| `.001` suffixes in exported mesh names | caused by history copies inside the master; avoid duplicate names before approval (renaming later changes the approved export) |
| Absolute texture paths into an old stage folder | copy textures into `source/blender/textures/`, relink `//textures/` |
| Master grew from 3.3 MB to 32 MB | save with `compress=True` |
| 6 parallel EEVEE renders hung the GPU driver | at most 3 parallel Blender renders |
| [Daniel] Reimport check failed at 24 fps, NLA tracks, KEY slot, clamped sliders | set 60 fps, mute NLA, assign the KEY slot, read raw GLB values (slider max clamps 1.0244 to 1.0) |
| [Daniel] Standard scripts did not rebuild `defeat_idle` byte for byte | rebuild only the clips that depend on the changed part, keep the others |
| [Nia] `render_clip_frames.py` on a reimported GLB showed a static face | sync the shape-key slot per frame before rendering |
| [Nia] Visual diff renders of the reimported GLB failed ("Object does not have geometry data") | the importer names the skinned mesh `<name>.001`; the node `<name>` is an EMPTY; pick the mesh by type |

## Process

| Problem | Solution that held |
|---|---|
| Approved kart silently replaced by a different (v2) kart in the working file | check every approved asset at task start (hash / signature / geometry), restore by copy, refit the driver |
| Self-score "at the edge of 90" treated as a pass | report the margin; the reviewer decides |
| Broad changes made other areas worse | one targeted correction per deviation, re-render, compare |
| [Tex] Many refinement rounds with the same method and the same reviewer complaint | two non-improving rounds → root cause → switch method for the component → still no gain → ask the reviewer |
| [Tex] A failed rebuild variant deleted the master | the rebuild script strict-checks sources before deleting; dated master copies before each pass |
| [Daniel] A rest lock against the approved file became impossible after the file was deleted | keep the approved master copy until the end of a task; replace it with vertex audits afterwards |
| [Nia] Reopening a frozen driver for a follow-up | new work area from the frozen master (hash checked) and `scripts_history/`, a full copy of the folder as backup, re-freeze with a new `*_G9_approved_sha256.txt` |
| [Nia] `pkill -f <script>` inside the same shell command killed that shell (exit 144); the runs never happened | never `pkill -f` a pattern that occurs in the running command line; stop background jobs by their ID |
| Scattered stage folders with absolute references | one self-contained folder per driver, temporary work in `work/` |
