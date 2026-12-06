# Rigging, face controls, correctives and the seated pose (steps 9–11)

Rig structure is kept compatible across drivers (same bone names where the anatomy allows), so engine code and the
export scripts work for every driver. Proportions, hair bones and face shapes are per driver.

## Contents
- Character skeleton (compatible bone names)
- Skin weights
- IK / FK and rig properties
- Fingers and the rim grip
- Face controls and expressions
- Corrective shape keys
- Secondary motion (hair, tails, accessories)
- Vehicle rig
- Seated pose and driver ↔ vehicle coupling
- Rig validation checklist

## Character skeleton (compatible bone names)

Pilot skeleton (57 bones, 44 deform). Keep these names; add driver-specific chains (hair, coat tails, ears) with a
clear prefix and `_01.._0N` numbering.

```
root → pelvis → spine → chest → neck → head
chest → clavicle.L/R → upper_arm.L/R → forearm.L/R → hand.L/R → {thumb,index,middle,ring,pinky}_01.L/R → _02.L/R
pelvis → thigh.L/R → shin.L/R → foot.L/R → toe.L/R
head → ponytail_01 → _02 → _03     (driver-specific secondary chain; + ponytail_ik)
non-deform controls: hand_ik.L/R (no parent), elbow_pole.L/R, foot_ik.L/R, knee_pole.L/R (children of root),
                     face_ctrl, eye_target (children of head), rig_props (child of root)
rig_props: ik_arm_L/R, ik_leg_L/R, ik_<chain> (FK↔IK blends), in_kart, hands_on_wheel
```

- Orientation: character faces −Y in Blender, Z up, root at the floor between the feet.
- Align limb bone rolls to the bend plane so switching FK → IK at rest moves no vertex (pilot: 9e-7 m).

## Skin weights

- Procedural, by region, using the `part_id` attribute: torso bands; bisector planes at elbows, wrists, knees and hips
  (blend across the joint loop); finger shells rigid to their segment; boot shafts blended foot ↔ shin; hair chains
  by distance along the chain.
- Rules: ≤ 4 influences per vertex, normalised, 0 unweighted vertices. Re-measure after every weight change.
- Rigid accessories (goggles, earrings, buckles) take 100 % of one bone.

## IK / FK and rig properties

- IK targets with in-plane poles for arms and legs; FK ↔ IK blend per limb as properties on `rig_props`.
- Two switch properties drive the vehicle coupling: `in_kart` (root follows the chassis, hair limits on) and
  `hands_on_wheel` (hand IK follows the steering column). Standing clips key both to 0, seated clips to 1.

## Fingers and the rim grip

- Finger poses are presets of curl per segment (fist, grip, loose, relaxed, open, plus genre gestures such as
  horns). Keep presets in one table so clips stay consistent.
- Rim grip: put the **palm on the rim surface** (the pilot's rim centre first sat 7 mm under the hand axis and ran
  through the palm), then fit each finger's curl against a model of the rim tube. Pilot fit: index 70/30°,
  middle 60/50°, ring 50/60°, pinky 50/40°, thumb 10°/90°; 50 hand vertices per hand within 1 cm of the rim, largest
  overlap 3.9 mm. Refit for every new steering wheel and hand size.
- Release / regrip: fingers open on the rim *before* the hand lifts; on return the open hand comes down onto the rim
  from above and closes there. This removed every glove-through-rim intersection.
- **Measure the hand's anatomy before tuning any pose** (Nia, two rejected rounds). In the hand-bone frame (origin
  at the wrist, u toward the middle knuckle, v toward the index, w = u × v toward the palm): palm thickness at the
  knuckles and over the thenar, palm width, thumb rest angle from the hand axis, knuckle line. Nia's approved hand
  (stylised, 1.62 m driver): palm 29 mm thick at the knuckles, 39 mm over the thenar, 84 mm wide; thumb rest 35°
  abducted with a thenar pad and a web to the index; a DIP bend; the knuckles on an arc. Her rejected hand had a
  55–64 mm block palm and a thumb glued to the index edge: no posture fixes that.
- **Joint limits in every preset and every optimiser**: finger MCP −20…90°, PIP −5…105°; thumb flexion across
  the palm −45…55°, palmar abduction −40…45°, IP −20…75°. An optimiser without hard limits found a grip with
  the thumb at 124° flexion; one with a silent clamp reported a value it never used. Clamp only with an explicit
  flag and log the clamp.
- Palm-side test: bend the index MCP *and* PIP joints when finding which side the palm is on; with a pre-curled
  finger rest the one-joint test returned the wrong side.
- **Enclosed grip** (Nia G6, the reviewer asked for more than a hook over the rim): the fingers wrap the outer side,
  ≈ 65 % of the rim under the hand hidden in the fist, plus `corr_grip_L/R` correctives for the rigid palm block and
  per-hand switches `grip_L` / `grip_R` keyed in every release. An enclosing fist cannot open on a thick rim without
  sweeping through it: open in stages (tips and thumb, then roots and hand) inside declared transit windows
  (Nia: ≤ 30 mm for ≤ 0.2 s).
- Check every hand posture **in a render next to the sheet crop**, not by its numbers: a hip fist turned +90° about
  the finger direction showed the palm and a hanging thumb; −60° gave the sheet's fist with the thumb on top.

## Face controls and expressions

- Float properties on `face_ctrl` drive shape keys through drivers (pilot: 29 controls → 39 shape keys, all driven;
  `eye_target` bone drives the `look_*` keys). The pilot control names:
  `blink_L blink_R eyes_squint eyes_wide eyes_happy lids_half lids_narrow lids_sad cheek_raise`
  `brow_up_L brow_up_R brow_down_L brow_down_R brow_inner_up brow_inner_down brow_angry brow_sad`
  `mouth_open smile frown mouth_flat mouth_smirk mouth_corners_down mouth_laugh mouth_clench`
  `expr_confident expr_excited expr_sad expr_angry` (composites).
- Keep the control names identical across drivers (engine code and clip authoring depend on them). The shapes behind
  them are per driver: a stoic driver's `smile` is smaller than an exuberant one's; add driver-specific controls if
  the sheet's expressions need them (record them in the brief).
- Build expressions as **sequential** shape keys: eyelids clip the eye shapes after the gaze moves; the mouth opens
  after the smirk is removed. Additive keys on decal shells otherwise push lids through irises.
- Store each expression recipe in a text block (`face_expressions`).
- Check every expression against the sheet's expression row (expression sheet render). Closed "happy arc" eyes are
  unsuitable for driving (the driver must look at the road).
- If the face-driver script is ever re-run, re-run the corrective-driver script afterwards: rebuilding face drivers
  replaced all shape-key drivers in the pilot.

## Corrective shape keys

- Measure first: distance of joint-zone vertices to the bone axis, posed vs rest (1.0 = no volume loss).
- `corr_elbow/knee/hip_L/R`: sculpted / computed at a reference bend, stored in rest space, driven by the joint's local
  rotation (so it also works under IK). Elbow and knee fully on at 110° (up to ×1.25); hip fully on at 90°, capped at
  1.0 (more pushed the seat into the hips).
- Pilot results (min / 5th percentile): hip 90° 0.17/0.31 → 0.45/0.52; knee 120° 0.23/0.26 → 0.33/0.38; elbow 135°
  0.10/0.31 → 0.13/0.35. Elbows past ~120° stay a limit of linear skinning without twist / helper bones.
- Correctives must never change the rest shape: compare the rest mesh before / after (design signature).

## Secondary motion (hair, tails, accessories)

- Chains of 2–3 bones, weighted by distance along the chain.
- In the vehicle: Limit Rotation per bone with influence tied to `in_kart`, so the chain is free outside the vehicle
  and cannot enter the seat or engine inside it. Validate with a sweep (pilot: 25 swing requests, 0 intersections).
- Motion is computed, not hand-keyed: a damped spring driven by the solved head motion (gravity, inertia, clamps,
  smooth soft-cap instead of hard clipping). Blend the chain onto the next loop's first frame at one-shot → loop
  hand-overs.

## Vehicle rig

Pilot vehicle rig (11 bones); keep the names for every vehicle so gameplay code is shared:

```
root → chassis → steer_fl → wheel_fl
               → steer_fr → wheel_fr
               → wheel_rl, wheel_rr, steering_column
               → CTRL_wheel_spin (local X)
root → CTRL_steer (local Y, Limit Rotation ±20°)
```

- Meshes are rigid bone children (no skinning). `CTRL_steer` yaws both front wheels and turns the steering wheel at
  3:1 (±60°; ±90° made the driver's arms cross). `CTRL_wheel_spin` spins all wheels; each `wheel_*` can add spin.
- Verify on the rig: steer 15° → front wheels 15°, wheel 45°, rear 0°; spin → every wheel the same angle, centre shift
  ≈ 0; a 40° steer request clamps to 20°. Armature object scale stays 1.0 (a 0.88 scale caused 77 mm misplacement on
  glTF reimport).

## Seated pose and driver ↔ vehicle coupling

- `POSE_seated` from parameters in a text block `pose_library`: root, ankle, knee pole, spine / chest lean, neck /
  head, grip twist, face.
- Fit it to the *approved* vehicle by optimisation. Objective: no penetration of hips, legs, torso, arms against
  seat, shell, chassis, steering wheel at steer centre, left and right; seat contact; IK error; ≥ 65 mm behind the
  back for hair and head motion. Pilot result: no penetration, hips 0.2 mm above the seat, IK error 0 mm.
- Coupling: `root` Child Of chassis (switch `in_kart`), `hand_ik.L/R` Child Of steering column (switch
  `hands_on_wheel`), without inheriting scale. The vehicle then drives the hands: steering, jolts and engine buzz move
  the driver correctly.
- Fit the driver to the vehicle, never the vehicle to the driver: the approved vehicle is locked.

## Rig validation checklist

- [ ] bones, deform count, constraint list, armature scale 1.0 (both rigs)
- [ ] max 4 influences, weight sums 1.0, 0 unweighted
- [ ] every face control moves only the intended region; every shape key has a driver
- [ ] steering / spin numbers as above; clamping works
- [ ] seated pose: inside test against every vehicle part at centre / full left / full right steer
- [ ] rest mesh, materials and UVs unchanged versus the approved Blender master (design signature)
- [ ] expression sheet and seated renders looked at and compared with the sheet
