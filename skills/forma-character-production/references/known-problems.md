# Known problems and proven solutions

Every row happened in the Mika Blaze pilot and the fix held to the end. Check here first when something looks wrong.

## Contents
- Forma
- Blender refinement
- Rigging and face
- Animation
- Export and archive
- Process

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
| Scaled vehicle armature misplaces meshes on glTF reimport | keep armature scale 1.0; export applies it if not |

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

## Export and archive

| Problem | Solution that held |
|---|---|
| Constraints / drivers not in glTF | bake every frame, mute constraints, remove drivers before export (`bake_export.py`) |
| Gameplay nodes animated in the vehicle clip | strip `root`, `wheel_*`, `CTRL_wheel_spin` channels (`glb_strip_channels.py`) |
| `.001` suffixes in exported mesh names | caused by history copies inside the master; avoid duplicate names before approval (renaming later changes the approved export) |
| Absolute texture paths into an old stage folder | copy textures into `source/blender/textures/`, relink `//textures/` |
| Master grew from 3.3 MB to 32 MB | save with `compress=True` |
| 6 parallel EEVEE renders hung the GPU driver | at most 3 parallel Blender renders |

## Process

| Problem | Solution that held |
|---|---|
| Approved kart silently replaced by a different (v2) kart in the working file | check every approved asset at task start (hash / signature / geometry), restore by copy, refit the driver |
| Self-score "at the edge of 90" treated as a pass | report the margin; the reviewer decides |
| Broad changes made other areas worse | one targeted correction per deviation, re-render, compare |
| Scattered stage folders with absolute references | one self-contained folder per driver, temporary work in `work/` |
